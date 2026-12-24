from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import LoadComposableNodes, Node
from launch_ros.descriptions import ComposableNode
from launch_ros.substitutions import FindPackageShare


def calibration_filter(container, name, output_imu_topic, enable_calibration):
    """Load the filter into a container that is already running, or give it its own process."""
    parameters = [
        {
            "input_imu_topic": LaunchConfiguration("raw_imu_topic"),
            "input_mag_topic": LaunchConfiguration("mag_topic"),
            "output_imu_topic": output_imu_topic,
            "output_mag_topic": LaunchConfiguration("calibrated_mag_topic"),
            "calibration_file": LaunchConfiguration("calibration_yaml"),
            "enable_calibration": enable_calibration,
        }
    ]
    if container:
        return LoadComposableNodes(
            target_container=container,
            composable_node_descriptions=[
                ComposableNode(
                    package="sura_imu",
                    plugin="sura_imu::CalibrationFilterNode",
                    name=name,
                    parameters=parameters,
                )
            ],
        )
    return Node(
        package="sura_imu",
        executable="calibration_filter",
        name=name,
        output="screen",
        parameters=parameters,
    )


def launch_setup(context, *args, **kwargs):
    container = LaunchConfiguration("container").perform(context)
    calibrated_imu_topic = LaunchConfiguration("calibrated_imu_topic")
    filtered_imu_topic = LaunchConfiguration("filtered_imu_topic")

    if LaunchConfiguration("environment").perform(context) == "sim":
        return [calibration_filter(container, "sura_imu_sim_relay", filtered_imu_topic, False)]

    return [
        calibration_filter(
            container,
            "sura_imu_calibration_filter",
            calibrated_imu_topic,
            LaunchConfiguration("use_calibration"),
        ),
        Node(
            package="imu_filter_madgwick",
            executable="imu_filter_madgwick_node",
            name="sura_imu_filter",
            output="screen",
            parameters=[
                PathJoinSubstitution([FindPackageShare("sura_imu"), "config", "imu_filter.yaml"])
            ],
            remappings=[
                ("imu/data_raw", calibrated_imu_topic),
                ("imu/mag", LaunchConfiguration("calibrated_mag_topic")),
                ("imu/data", filtered_imu_topic),
            ],
        ),
    ]


def generate_launch_description():
    calibration_file = PathJoinSubstitution(
        [FindPackageShare("sura_imu"), "config", "sura_imu_calibration.yaml"]
    )

    return LaunchDescription(
        [
            # Container that runs the calibration filter. Without one, it has its own process.
            DeclareLaunchArgument("container", default_value=""),
            DeclareLaunchArgument("environment", default_value="real"),
            DeclareLaunchArgument(
                "raw_imu_topic",
                default_value="controller/imu_broadcaster/imu",
            ),
            DeclareLaunchArgument(
                "mag_topic",
                default_value="controller/magnetometer_broadcaster/mag",
            ),
            DeclareLaunchArgument(
                "calibrated_imu_topic",
                default_value="imu/data_raw",
            ),
            DeclareLaunchArgument(
                "calibrated_mag_topic",
                default_value="imu/mag",
            ),
            DeclareLaunchArgument(
                "filtered_imu_topic",
                default_value="sensors/imu",
            ),
            DeclareLaunchArgument("use_calibration", default_value="true"),
            DeclareLaunchArgument("calibration_yaml", default_value=calibration_file),
            OpaqueFunction(function=launch_setup),
        ]
    )
