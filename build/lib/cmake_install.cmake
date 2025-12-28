# Install script for directory: /media/hyb/DPP/dpp-llvm/llvm/lib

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
  include("/media/hyb/DPP/build/lib/IR/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/FuzzMutate/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/FileCheck/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/InterfaceStub/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/IRReader/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/CodeGen/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/BinaryFormat/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Bitcode/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Bitstream/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/DWARFLinker/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Extensions/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Frontend/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Transforms/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Linker/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Analysis/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/LTO/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/MC/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/MCA/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Object/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/ObjectYAML/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Option/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Remarks/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/DebugInfo/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/ExecutionEngine/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Target/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/AsmParser/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/LineEditor/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/ProfileData/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Passes/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/TextAPI/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/ToolDrivers/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/XRay/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/Testing/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/WindowsManifest/cmake_install.cmake")
  include("/media/hyb/DPP/build/lib/DPP/cmake_install.cmake")

endif()

