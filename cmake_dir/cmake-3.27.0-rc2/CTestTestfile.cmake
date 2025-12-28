# CMake generated Testfile for 
# Source directory: /home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2
# Build directory: /home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2
# 
# This file includes the relevant testing commands required for 
# testing this directory and lists subdirectories to be tested as well.
include("/home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/Tests/EnforceConfig.cmake")
add_test([=[SystemInformationNew]=] "/home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/bin/cmake" "--system-information" "-G" "Unix Makefiles")
set_tests_properties([=[SystemInformationNew]=] PROPERTIES  _BACKTRACE_TRIPLES "/home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/CMakeLists.txt;519;add_test;/home/sunny/my/DPP/cmake_dir/cmake-3.27.0-rc2/CMakeLists.txt;0;")
subdirs("Source/kwsys")
subdirs("Utilities/std")
subdirs("Utilities/KWIML")
subdirs("Utilities/cmlibrhash")
subdirs("Utilities/cmzlib")
subdirs("Utilities/cmcurl")
subdirs("Utilities/cmnghttp2")
subdirs("Utilities/cmexpat")
subdirs("Utilities/cmbzip2")
subdirs("Utilities/cmzstd")
subdirs("Utilities/cmliblzma")
subdirs("Utilities/cmlibarchive")
subdirs("Utilities/cmjsoncpp")
subdirs("Utilities/cmlibuv")
subdirs("Source/CursesDialog/form")
subdirs("Utilities/cmcppdap")
subdirs("Source")
subdirs("Utilities")
subdirs("Tests")
subdirs("Auxiliary")
