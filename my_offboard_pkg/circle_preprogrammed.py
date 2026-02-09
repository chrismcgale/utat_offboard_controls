import rclpy
from my_offboard_pkg.offboard_base import OffboardBase

class CirclePreprogrammed(OffboardBase):
    def __init__(self):
        super().__init__('circle_preprogrammed')
        self.takeoff_position = [0.0, 0.0, -5.0]
        self.waypoints = self.generate_circle_waypoints(
            radius=5.0, 
            center=[-5.0, 0.0], 
            altitude=-5.0, 
            num_points=36
        )
    
    def timer_callback(self):
        self.publish_offboard_control_mode()
        
        if self.state == "TAKEOFF":
            if self.handle_takeoff(self.takeoff_position):
                self.state = "FLYING_CIRCLE"
                self.get_logger().info("Takeoff complete, starting circle")
        
        elif self.state == "FLYING_CIRCLE":
            target = self.waypoints[self.waypoint_index]
            self.publish_trajectory_setpoint(target)
            if self.reached_waypoint(target, threshold=2.0):
                self.waypoint_index = (self.waypoint_index + 1) % len(self.waypoints)
                if self.waypoint_index == 0:
                    self.state = "LANDING"
                    self.get_logger().info("Circle complete, landing")
        
        elif self.state == "LANDING":
            self.handle_landing()
        
        elif self.state == "DISARM":
            self.handle_disarm()
        
        self.counter += 1

def main(args=None):
    rclpy.init(args=args)
    node = CirclePreprogrammed()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
