import math
import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.node import Node


class GezginParamNode(Node):
    def __init__(self):
        super().__init__('gezgin_node')
        self.declare_parameter('waypoints', [0.5, 0.0, 0.0])


def yaw_to_quaternion(yaw: float):
    half = yaw * 0.5
    return 0.0, 0.0, math.sin(half), math.cos(half)


def make_pose(navigator: BasicNavigator, x: float, y: float, yaw: float) -> PoseStamped:
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    qx, qy, qz, qw = yaw_to_quaternion(float(yaw))
    pose.pose.orientation.x = qx
    pose.pose.orientation.y = qy
    pose.pose.orientation.z = qz
    pose.pose.orientation.w = qw
    return pose


def main(args=None):
    rclpy.init(args=args)

    param_node = GezginParamNode()
    raw_waypoints = param_node.get_parameter('waypoints').value

    waypoints = []
    if isinstance(raw_waypoints, (list, tuple)) and len(raw_waypoints) > 0:
        if isinstance(raw_waypoints[0], (list, tuple)):
            for item in raw_waypoints:
                if len(item) >= 3:
                    waypoints.append((float(item[0]), float(item[1]), float(item[2])))
        else:
            for i in range(0, len(raw_waypoints) - 2, 3):
                waypoints.append((
                    float(raw_waypoints[i]),
                    float(raw_waypoints[i + 1]),
                    float(raw_waypoints[i + 2]),
                ))

    if not waypoints:
        param_node.get_logger().error('Geçerli waypoint bulunamadı!')
        param_node.destroy_node()
        rclpy.shutdown()
        return

    navigator = BasicNavigator()
    param_node.get_logger().info('Nav2 aktif olması bekleniyor...')
    navigator.waitUntilNav2Active()

    for idx, (x, y, yaw) in enumerate(waypoints, start=1):
        goal_pose = make_pose(navigator, x, y, yaw)
        param_node.get_logger().info(f'[{idx}/{len(waypoints)}] Hedefe gidiliyor: x={x}, y={y}, yaw={yaw}')
        navigator.goToPose(goal_pose)

        while not navigator.isTaskComplete():
            feedback = navigator.getFeedback()
            if feedback is not None:
                rem = feedback.distance_remaining
                param_node.get_logger().info(f'  Kalan mesafe: {rem:.2f} m', throttle_duration_sec=3.0)

        result = navigator.getResult()
        if result == TaskResult.SUCCEEDED:
            param_node.get_logger().info(f'SONUÇ [{idx}]: BAŞARILI (SUCCEEDED)')
        elif result == TaskResult.CANCELED:
            param_node.get_logger().warn(f'SONUÇ [{idx}]: İPTAL EDİLDİ (CANCELED)')
        elif result == TaskResult.FAILED:
            param_node.get_logger().error(f'SONUÇ [{idx}]: BAŞARISIZ (FAILED)')
        else:
            param_node.get_logger().warn(f'SONUÇ [{idx}]: BİLİNMİYOR ({result})')

    param_node.get_logger().info('Tüm noktalar tamamlandı.')
    param_node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
