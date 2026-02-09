import rclpy
from my_offboard_pkg.offboard_base import OffboardBase

class Interactive(OffboardBase):
    def __init__(self):
        super().__init__('interactive')

        self.state = "TAKEOFF"
        self.waypoint_index = 0
        self.waypoints = [
            [0.0, 0.0, -5.0],    # Takeoff to 5m
            [5.0, 0.0, -5.0],    # Move North
            [5.0, 5.0, -5.0],    # Move East
            [0.0, 5.0, -5.0],    # Move South
            [0.0, 0.0, -5.0],    # Back to start
        ]
    

    def timer_callback(self):
            self.publish_offboard_control_mode()
            
            if self.state == "TAKEOFF":
                self.publish_trajectory_setpoint(self.waypoints[0])
                if self.counter == 10:
                    self.set_offboard_mode()
                if self.counter == 20:
                    self.arm()
                if self.counter > 20 and self.reached_waypoint():
                    self.state = "FLYING_PATTERN"
                    self.waypoint_index = 1
                    self.get_logger().info("Takeoff complete, starting pattern")
            
            elif self.state == "FLYING_PATTERN":
                self.publish_trajectory_setpoint(self.waypoints[self.waypoint_index])
                if self.reached_waypoint():
                    self.waypoint_index += 1
                    if self.waypoint_index >= len(self.waypoints):
                        self.state = "LANDING"
                        self.get_logger().info("Pattern complete, landing")
                    else:
                        self.get_logger().info(f"Waypoint reached, heading to {self.waypoint_index}")
            
            elif self.state == "LANDING":
                self.land()
                # Check if we're on the ground (z close to 0)
                if self.current_position[2] > -0.5:  # Near ground level
                    self.state = "DISARM"
                    self.get_logger().info("On ground, disarming")

            elif self.state == "DISARM":
                self.disarm()
                self.state = "DONE"
                self.get_logger().info("Disarmed, mission complete")

            elif self.state == "DONE":
                pass            
            
            self.counter += 1


def main(args=None):
    rclpy.init(args=args)
    node = Interactive()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
