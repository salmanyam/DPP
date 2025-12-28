# Install script for directory: /media/hyb/DPP/dpp-llvm/llvm

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/usr/local")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Debug")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Install shared libraries without execute permission?
if(NOT DEFINED CMAKE_INSTALL_SO_NO_EXE)
  set(CMAKE_INSTALL_SO_NO_EXE "1")
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set default install directory permissions.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/usr/bin/objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "llvm-headers" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include" TYPE DIRECTORY FILES
    "/media/hyb/DPP/dpp-llvm/llvm/include/llvm"
    "/media/hyb/DPP/dpp-llvm/llvm/include/llvm-c"
    FILES_MATCHING REGEX "/[^/]*\\.def$" REGEX "/[^/]*\\.h$" REGEX "/[^/]*\\.td$" REGEX "/[^/]*\\.inc$" REGEX "/LICENSE\\.TXT$")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "llvm-headers" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include" TYPE DIRECTORY FILES
    "/media/hyb/DPP/build/include/llvm"
    "/media/hyb/DPP/build/include/llvm-c"
    FILES_MATCHING REGEX "/[^/]*\\.def$" REGEX "/[^/]*\\.h$" REGEX "/[^/]*\\.gen$" REGEX "/[^/]*\\.inc$" REGEX "/CMakeFiles$" EXCLUDE REGEX "/config\\.h$" EXCLUDE)
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "cmake-exports" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/llvm" TYPE FILE FILES "/media/hyb/DPP/build/lib/cmake/llvm/LLVMConfigExtensions.cmake")
endif()

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for each subdirectory.
  include("/media/hyb/DPP/build/lib/Demangle/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Support/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/TableGen/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/TableGen/cmake_install.cmake")
  include("/media/hyb/DPP/build/include/llvm/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/FileCheck/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/PerfectShuffle/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/count/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/not/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/yaml-bench/cmake_install.cmake")
  include("/media/hyb/DPP/build/projects/cmake_install.cmake")
  include("/media/hyb/DPP/build/tools/cmake_install.cmake")
  include("/media/hyb/DPP/build/runtimes/cmake_install.cmake")
  include("/media/hyb/DPP/build/examples/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/lit/cmake_install.cmake")
  include("/media/hyb/DPP/build/test/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/unittest/cmake_install.cmake")
  include("/media/hyb/DPP/build/docs/cmake_install.cmake")
  include("/media/hyb/DPP/build/cmake/modules/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/llvm-lit/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/benchmark/cmake_install.cmake")
  include("/media/hyb/DPP/build/benchmarks/cmake_install.cmake")
  include("/media/hyb/DPP/build/utils/llvm-locstats/cmake_install.cmake")

endif()

if(CMAKE_INSTALL_COMPONENT)
  set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INSTALL_COMPONENT}.txt")
else()
  set(CMAKE_INSTALL_MANIFEST "install_manifest.txt")
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
file(WRITE "/media/hyb/DPP/build/${CMAKE_INSTALL_MANIFEST}"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
