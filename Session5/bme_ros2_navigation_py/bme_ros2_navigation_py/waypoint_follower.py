import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from nav2_msgs.action import NavigateToPose

class WaypointFollower(Node):
    def __init__(self):
        super().__init__('waypoint_follower')
        self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
        self.waypoints = [
            (1.0, 2.0, 0.0),
            (2.5, -1.0, 0.0),
            (0.0, 0.0, 0.0)
        ]
        self.current_waypoint_idx = 0
        self.send_next_goal()

    def send_next_goal(self):
        if self.current_waypoint_idx >= len(self.waypoints):
            self.get_logger().info("All waypoints reached!")
            return

        # LOGGING: Notify the user which waypoint is being targeted
        waypoint_num = self.current_waypoint_idx + 1
        self.get_logger().info(f"Navigating to Waypoint {waypoint_num}...")

        x, y, yaw = self.waypoints[self.current_waypoint_idx]
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.header.stamp = self.get_clock().now().to_msg()
        goal_msg.pose.pose.position.x = x
        goal_msg.pose.pose.position.y = y
        goal_msg.pose.pose.orientation.w = 1.0 
        
        self._action_client.wait_for_server()
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('Goal rejected')
            return
        
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        # LOGGING: Confirm arrival
        waypoint_num = self.current_waypoint_idx + 1
        self.get_logger().info(f"Waypoint {waypoint_num} Reached!")
        
        self.current_waypoint_idx += 1
        self.send_next_goal()

def main(args=None):
    rclpy.init(args=args)
    node = WaypointFollower()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()