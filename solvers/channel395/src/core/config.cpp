#include "core/config.hpp"

#include <fstream>
#include <stdexcept>
#include <vector>

namespace ch395::core {

static std::string trim(const std::string& s) {
    const auto b = s.find_first_not_of(" \t\r");
    if (b == std::string::npos) return "";
    const auto e = s.find_last_not_of(" \t\r");
    return s.substr(b, e - b + 1);
}

void Config::parse(const std::string& text) {
    std::istringstream in(text);
    std::string line, section;
    int lineno = 0;
    while (std::getline(in, line)) {
        ++lineno;
        const auto c = line.find_first_of("#;");
        if (c != std::string::npos) line = line.substr(0, c);
        line = trim(line);
        if (line.empty()) continue;
        if (line.front() == '[') {
            if (line.back() != ']') throw std::runtime_error("config line " + std::to_string(lineno) + ": bad section");
            section = trim(line.substr(1, line.size() - 2));
            continue;
        }
        const auto eq = line.find('=');
        if (eq == std::string::npos)
            throw std::runtime_error("config line " + std::to_string(lineno) + ": expected key = value");
        const std::string key = trim(line.substr(0, eq));
        values_[section.empty() ? key : section + "." + key] = trim(line.substr(eq + 1));
    }
}

void Config::load(const std::string& path, MPI_Comm comm) {
    int rank = 0;
    MPI_Comm_rank(comm, &rank);
    std::string text;
    long n = 0;
    if (rank == 0 && !path.empty()) {
        std::ifstream f(path);
        if (!f) {
            n = -1;
        } else {
            std::ostringstream ss;
            ss << f.rdbuf();
            text = ss.str();
            n = static_cast<long>(text.size());
        }
    }
    MPI_Bcast(&n, 1, MPI_LONG, 0, comm);
    if (n < 0) throw std::runtime_error("cannot open config file: " + path);
    std::vector<char> buf(text.begin(), text.end());
    buf.resize(static_cast<size_t>(n));
    if (n > 0) MPI_Bcast(buf.data(), static_cast<int>(n), MPI_CHAR, 0, comm);
    parse(std::string(buf.begin(), buf.end()));
}

void Config::set(const std::string& assignment) {
    const auto eq = assignment.find('=');
    if (eq == std::string::npos) throw std::runtime_error("--set expects section.key=value, got " + assignment);
    values_[trim(assignment.substr(0, eq))] = trim(assignment.substr(eq + 1));
}

} // namespace ch395::core
