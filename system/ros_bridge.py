"""Forward results from the same frame on two ROS topics without sending images."""
import json
import sys
import rclpy
from std_msgs.msg import String

rclpy.init(args=[])
node = rclpy.create_node("object_aruco_camera")
try:
    marker_pub = node.create_publisher(String,"/camera/aruco",1)
    obj_pub = node.create_publisher(String,"/camera/objects",1)
    print("READY", flush=True)
    for line in sys.stdin:
        if not rclpy.ok():
            break
        header=json.loads(line)
        markers=header.pop("markers")
        objects=header.pop("objects")
        marker_pub.publish(String(data=json.dumps(dict(header,markers=markers))))
        obj_pub.publish(String(data=json.dumps(dict(header,objects=objects))))
        rclpy.spin_once(node,timeout_sec=0)
finally:
    node.destroy_node()
    rclpy.try_shutdown()
