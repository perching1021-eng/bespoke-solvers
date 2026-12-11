#include "check.hpp"
#include "core/config.hpp"

using ch395::core::Config;

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    {
        Config c;
        c.parse("top = 1\n# comment\n[case]\nnu = 2e-5   ; trailing comment\nname = channel395\n"
                "[run]\nverbose = on\n");
        CHECK(c.get<int>("top", 0) == 1);
        CHECK_NEAR(c.get<double>("case.nu", 0.0), 2e-5, 1e-20);
        CHECK(c.get<std::string>("case.name", "") == "channel395");
        CHECK(c.get<bool>("run.verbose", false));
        CHECK(c.get<int>("missing.key", 7) == 7);
        CHECK(c.used().at("missing.key").find("default") != std::string::npos);
        CHECK_THROWS(c.get<int>("case.name", 0));
        CHECK_THROWS(c.require<double>("nope"));
        c.set("case.nu = 1e-3");
        CHECK_NEAR(c.get<double>("case.nu", 0.0), 1e-3, 1e-15);
        CHECK_THROWS(c.set("no_equals_sign"));
        Config bad;
        CHECK_THROWS(bad.parse("[unterminated\n"));
        CHECK_THROWS(bad.parse("just words\n"));
    }
    const int rc = finish("test_config");
    MPI_Finalize();
    return rc;
}
