from _00_foundation_runner import run_suite

if __name__ == "__main__":
    run_suite("02-debug", ["02-debug_tester.cpp", "02-debug_tools_tester.cpp", "02-debug_dot_tester.cpp", "02-debug_dot_random_tester.cpp",
                           "02-debug_lite_tester.cpp", "02-debug_lite_shared_tester.cpp", "02-debug_no-local_tester.cpp"], "02-debug_compile_tester.py")
