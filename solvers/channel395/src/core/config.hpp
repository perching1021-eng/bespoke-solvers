#pragma once
// INI-style run configuration: "[section]" headers, "key = value" lines, '#' or ';' comments.
// Keys are addressed as "section.key". Rank 0 reads the file and broadcasts it (no file-system
// storm at large rank counts). Every get<> records the effective value, so run.json shows exactly
// what the run used, defaults included.
#include <map>
#include <mpi.h>
#include <sstream>
#include <stdexcept>
#include <string>
#include <type_traits>

namespace ch395::core {

class Config {
  public:
    // Parse text (throws std::runtime_error on malformed lines).
    void parse(const std::string& text);
    // Rank 0 reads `path` (if non-empty), then broadcasts it; collective on comm.
    void load(const std::string& path, MPI_Comm comm);
    // Override from the command line: "section.key=value".
    void set(const std::string& assignment);

    bool has(const std::string& key) const { return values_.count(key) != 0; }

    template <class T> T get(const std::string& key, const T& fallback) const {
        auto it = values_.find(key);
        if (it == values_.end()) {
            std::ostringstream os;
            os << fallback;
            used_[key] = os.str() + "  (default)";
            return fallback;
        }
        used_[key] = it->second;
        return convert<T>(key, it->second);
    }
    // Required key: throws if missing.
    template <class T> T require(const std::string& key) const {
        auto it = values_.find(key);
        if (it == values_.end()) throw std::runtime_error("missing required config key: " + key);
        used_[key] = it->second;
        return convert<T>(key, it->second);
    }

    // Record a value the run derived elsewhere (e.g. from an input file) so run.json shows it with the
    // effective config. Not readable with get<>; for provenance and the hold-out retuning check only.
    void record(const std::string& key, const std::string& value) { used_[key] = value; }

    const std::map<std::string, std::string>& used() const { return used_; }
    const std::map<std::string, std::string>& all() const { return values_; }

  private:
    template <class T> static T convert(const std::string& key, const std::string& v) {
        std::istringstream is(v);
        T out{};
        if constexpr (std::is_same_v<T, bool>) {
            if (v == "true" || v == "on" || v == "yes" || v == "1") return true;
            if (v == "false" || v == "off" || v == "no" || v == "0") return false;
            throw std::runtime_error("config " + key + ": not a bool: " + v);
        } else if constexpr (std::is_same_v<T, std::string>) {
            return v;
        } else {
            is >> out;
            if (is.fail() || !is.eof())
                throw std::runtime_error("config " + key + ": cannot parse '" + v + "'");
            return out;
        }
    }
    std::map<std::string, std::string> values_;
    mutable std::map<std::string, std::string> used_;
};

} // namespace ch395::core
