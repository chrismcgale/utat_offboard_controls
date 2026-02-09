import math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from px4_msgs.msg import OffboardControlMode, TrajectorySetpoint, VehicleCommand, VehicleLocalPosition

class OffboardBase(Node):
    def __init__(self, name):
        super().__init__(name)
        
        # Publishers
        self.offboard_control_mode_pub = self.create_publisher(
            OffboardControlMode, '/fmu/in/offboard_control_mode', 10)
        self.trajectory_setpoint_pub = self.create_publisher(
            TrajectorySetpoint, '/fmu/in/trajectory_setpoint', 10)
        self.vehicle_command_pub = self.create_publisher(
            VehicleCommand, '/fmu/in/vehicle_command', 10)
        
        qos_profile = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        
        # Subscriber
        self.vehicle_local_position_sub = self.create_subscription(
            VehicleLocalPosition,
            '/fmu/out/vehicle_local_position',
            self.position_callback,
            qos_profile
        )
        
        # Common state variables
        self.current_position = [0.0, 0.0, 0.0]
        self.counter = 0
        self.state = "TAKEOFF"
        self.waypoint_index = 0
        self.waypoints = []
        self.arm_attempts = 0
        self.max_arm_attempts = 10

        self.disarm_attempts = 0
        self.max_disarm_attempts = 20  # Try for 2 seconds
        
        self.timer = self.create_timer(0.1, self.timer_callback)
    
    def position_callback(self, msg):
        self.current_position = [msg.x, msg.y, msg.z]
    
    def reached_waypoint(self, target, threshold=0.5):
        distance = math.sqrt(
            (self.current_position[0] - target[0])**2 +
            (self.current_position[1] - target[1])**2 +
            (self.current_position[2] - target[2])**2
        )
        return distance < threshold
    
    def land(self):
        msg = TrajectorySetpoint()
        msg.position = [self.current_position[0], self.current_position[1], 0.0]
        msg.yaw = 0.0
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.trajectory_setpoint_pub.publish(msg)
    
    def publish_offboard_control_mode(self):
        msg = OffboardControlMode()
        msg.position = True
        msg.velocity = False
        msg.acceleration = False
        msg.attitude = False
        msg.body_rate = False
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.offboard_control_mode_pub.publish(msg)
    
    def publish_trajectory_setpoint(self, position):
        msg = TrajectorySetpoint()
        msg.position = position
        msg.yaw = 0.0
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.trajectory_setpoint_pub.publish(msg)
    
    def arm(self):
        msg = VehicleCommand()
        msg.command = VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM
        msg.param1 = 1.0
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.vehicle_command_pub.publish(msg)
    
    def disarm(self):
        msg = VehicleCommand()
        msg.command = VehicleCommand.VEHICLE_CMD_COMPONENT_ARM_DISARM
        msg.param1 = 0.0
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.vehicle_command_pub.publish(msg)
    
    def set_offboard_mode(self):
        msg = VehicleCommand()
        msg.command = VehicleCommand.VEHICLE_CMD_DO_SET_MODE
        msg.param1 = 1.0
        msg.param2 = 6.0
        msg.target_system = 1
        msg.target_component = 1
        msg.source_system = 1
        msg.source_component = 1
        msg.from_external = True
        msg.timestamp = int(self.get_clock().now().nanoseconds / 1000)
        self.vehicle_command_pub.publish(msg)
    
    # Common mission state handlers
    def handle_takeoff(self, takeoff_position):
        """Standard takeoff sequence"""
        self.publish_trajectory_setpoint(takeoff_position)
        if self.counter == 10:
            self.set_offboard_mode()
        if self.counter == 50:
            self.arm()
        if self.counter > 50 and self.reached_waypoint(takeoff_position):
            return True  # Takeoff complete
        return False
    
    def handle_landing(self):
        """Standard landing sequence"""
        self.land()
        if self.current_position[2] == 0.0:
            self.state = "DISARM"
            self.get_logger().info("On ground, disarming")
    
    def handle_disarm(self):
        """Standard disarm sequence with retry logic"""
        if self.disarm_attempts < self.max_disarm_attempts:
            self.disarm()
            self.disarm_attempts += 1
            if self.disarm_attempts % 5 == 0:  # Log every 0.5 seconds
                self.get_logger().info(f"Disarm attempt {self.disarm_attempts}/{self.max_disarm_attempts}")
        else:
            self.state = "DONE"
            self.get_logger().info("Mission complete (disarm timeout)")
    
    def generate_circle_waypoints(self, radius, center, altitude, num_points=36):
        """Generate waypoints for a circle pattern"""
        waypoints = []
        for i in range(num_points):
            angle = (2 * math.pi * i) / num_points
            x = center[0] + radius * math.cos(angle)
            y = center[1] + radius * math.sin(angle)
            waypoints.append([x, y, altitude])
        return waypoints
    
    def generate_square_waypoints(self, side_length, altitude=-5.0):
        """Generate waypoints for a square pattern"""
        return [
            [0.0, 0.0, altitude],
            [side_length, 0.0, altitude],
            [side_length, side_length, altitude],
            [0.0, side_length, altitude],
            [0.0, 0.0, altitude],
        ]
