# Install script for directory: /media/hyb/DPP/dpp-llvm/llvm/unittests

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

if(NOT CMAKE_INSTALL_LOCAL_ONLY)
  # Include the install script for each subdirectory.
  include("/media/hyb/DPP/build/unittests/ADT/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Analysis/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/AsmParser/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/BinaryFormat/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Bitcode/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Bitstream/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/CodeGen/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/DebugInfo/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Demangle/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/ExecutionEngine/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/FileCheck/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Frontend/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/FuzzMutate/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/InterfaceStub/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/IR/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/LineEditor/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Linker/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/MC/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/MI/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Object/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/ObjectYAML/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Option/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Remarks/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Passes/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/ProfileData/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Support/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/TableGen/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Target/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/TextAPI/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/Transforms/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/XRay/cmake_install.cmake")
  include("/media/hyb/DPP/build/unittests/tools/cmake_install.cmake")

endif()

