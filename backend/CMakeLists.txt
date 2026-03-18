cmake_minimum_required(VERSION 3.8)
project(lunarbot)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# find dependencies
find_package(ament_cmake REQUIRED)

# Install directories
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

install(PROGRAMS
  api/advanced_backend.py
  api/ros_backend.py
  DESTINATION lib/${PROJECT_NAME}/api
)

install(PROGRAMS
  navigation/slam_navigation.py
  DESTINATION lib/${PROJECT_NAME}/navigation
)

install(PROGRAMS
  perception/object_detection.py
  perception/object_detection_demo.py
  perception/semantic_segmentation.py
  DESTINATION lib/${PROJECT_NAME}/perception
)

install(PROGRAMS
  simulation/lunarbot_launcher.py
  simulation/lunarbot_navigation_simulator.py
  simulation/navigation_demo.py
  simulation/web_navigation_simulator.py
  DESTINATION lib/${PROJECT_NAME}/simulation
)

install(DIRECTORY utils
  DESTINATION lib/${PROJECT_NAME}/utils
)

ament_package()
