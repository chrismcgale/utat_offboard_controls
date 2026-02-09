import rclpy
import threading
from my_offboard_pkg.offboard_base import OffboardBase

class SquareRuntime(OffboardBase):
    def __init__(self):
        super().__init__('square_runtime')
        self.hover_position = [0.0, 0.0, -5.0]
        self.waypoints = [self.hover_position]
        self.get_logger().info("Drone initialized. Will takeoff and wait for pattern input.")
    
    def timer_callback(self):
        self.publish_offboard_control_mode()
        
        if self.state == "TAKEOFF":
            if self.handle_takeoff(self.hover_position):
                self.state = "WAITING_FOR_INPUT"
                self.get_logger().info("Takeoff complete, waiting for pattern")
        
        elif self.state == "WAITING_FOR_INPUT":
            self.publish_trajectory_setpoint(self.hover_position)
        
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
    
    def start_pattern(self, side_length):
        if self.state == "WAITING_FOR_INPUT":
            self.waypoints = self.generate_square_waypoints(side_length)
            self.waypoint_index = 1
            self.state = "FLYING_PATTERN"
            self.get_logger().info(f"Starting square pattern with {side_length}m sides")
    
    def handle_user_input(self):
        while rclpy.ok() and self.state != "DONE":
            if self.state == "WAITING_FOR_INPUT":
                try:
                    print("\n>>> Enter square side length (meters): ", end='', flush=True)
                    side_length = float(input())
                    if side_length <= 0:
                        print("Error: Side length must be positive.")
                        continue
                    self.start_pattern(side_length)
                    break
                except ValueError:
                    print("Error: Invalid input. Please enter a number.")
                except EOFError:
                    break
            else:
                threading.Event().wait(0.5)

def main(args=None):
    rclpy.init(args=args)
    node = SquareRuntime()
    threading.Thread(target=node.handle_user_input, daemon=True).start()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
