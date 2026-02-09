import rclpy
from my_offboard_pkg.offboard_base import OffboardBase

class SquarePreprogrammed(OffboardBase):
    def __init__(self):
        super().__init__('square_preprogrammed')
        self.waypoints = self.generate_square_waypoints(side_length=5.0)
    
    def timer_callback(self):
        self.publish_offboard_control_mode()
        
        if self.state == "TAKEOFF":
            if self.handle_takeoff(self.waypoints[0]):
                self.state = "FLYING_PATTERN"
                self.waypoint_index = 1
                self.get_logger().info("Takeoff complete, starting pattern")
        
        elif self.state == "FLYING_PATTERN":
            self.publish_trajectory_setpoint(self.waypoints[self.waypoint_index])
            if self.reached_waypoint(self.waypoints[self.waypoint_index]):
                self.waypoint_index += 1
                if self.waypoint_index >= len(self.waypoints):
                    self.state = "LANDING"
                    self.get_logger().info("Pattern complete, landing")
                else:
                    self.get_logger().info(f"Waypoint {self.waypoint_index}/{len(self.waypoints)-1} reached")
        
        elif self.state == "LANDING":
            self.handle_landing()
        
        elif self.state == "DISARM":
            self.handle_disarm()
        
        self.counter += 1

def main(args=None):
    rclpy.init(args=args)
    node = SquarePreprogrammed()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
