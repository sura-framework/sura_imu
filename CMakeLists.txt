cmake_minimum_required(VERSION 3.8)
project(sura_imu)

if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release CACHE STRING "Build type" FORCE)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(ament_index_cpp REQUIRED)
find_package(rclcpp REQUIRED)
find_package(rclcpp_components REQUIRED)
find_package(sensor_msgs REQUIRED)

# The filter can share a process with other nodes. It also has its own executable.
add_library(sura_imu_nodes SHARED src/calibration_filter.cpp)
ament_target_dependencies(sura_imu_nodes
  ament_index_cpp
  rclcpp
  rclcpp_components
  sensor_msgs
)
target_compile_features(sura_imu_nodes PUBLIC cxx_std_17)
rclcpp_components_register_node(sura_imu_nodes
  PLUGIN "sura_imu::CalibrationFilterNode" EXECUTABLE calibration_filter)

foreach(target calibration_wizard calibrate_gyro calibrate_magnetometer calibrate_compass)
  add_executable(${target} src/calibration_wizard.cpp)
  ament_target_dependencies(${target}
    ament_index_cpp
    rclcpp
    sensor_msgs
  )
  target_compile_features(${target} PUBLIC cxx_std_17)
endforeach()

target_compile_definitions(calibrate_gyro PRIVATE SURA_IMU_DEFAULT_MODE=\"gyro\")
target_compile_definitions(calibrate_magnetometer PRIVATE SURA_IMU_DEFAULT_MODE=\"mag\")
target_compile_definitions(calibrate_compass PRIVATE SURA_IMU_DEFAULT_MODE=\"compass\")

install(TARGETS sura_imu_nodes
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin
)

install(TARGETS
  calibration_wizard
  calibrate_gyro
  calibrate_magnetometer
  calibrate_compass
  DESTINATION lib/${PROJECT_NAME}
)

install(DIRECTORY launch config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
