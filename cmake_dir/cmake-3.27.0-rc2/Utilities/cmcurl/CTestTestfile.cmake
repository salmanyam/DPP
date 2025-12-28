# CMake generated Testfile for 
# Source directory: /home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/Utilities/cmcurl
# Build directory: /home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/Utilities/cmcurl
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
add_test([=[curl]=] "curltest" "http://open.cdash.org/user.php")
set_tests_properties([=[curl]=] PROPERTIES  _BACKTRACE_TRIPLES "/home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/Utilities/cmcurl/CMakeLists.txt;1580;add_test;/home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/Utilities/cmcurl/CMakeLists.txt;0;")
subdirs("lib")
