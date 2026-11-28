cmake_minimum_required(VERSION 3.20)
project(Demo LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_library(MathLib
    src/math.cpp
    src/vector.cpp
)

add_executable(App
    src/main.cpp
)

target_link_libraries(App PRIVATE MathLib)
