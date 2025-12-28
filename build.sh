#!/bin/bash
  
# go to the dpp-llvm dir
cd dpp-llvm

# create a build directory and cd into it
mkdir -p build && cd build

# configure the build
cmake -DLLVM_EXTERNAL_PROJECTS=SVF -DLLVM_EXTERNAL_SVF_SOURCE_DIR=/media/hyb/DPP/SVF -DCMAKE_BUILD_TYPE=Debug -DLLVM_TARGETS_TO_BUILD="ARM;AArch64" -G Ninja ../llvm
#abstract path!!!!!
# build
ninja
