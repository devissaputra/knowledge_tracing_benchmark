"""Fail closed if a synthetic test tries to connect to a network."""
import socket
def blocked(*args, **kwargs):
    raise RuntimeError("Network access is prohibited in synthetic verification")
socket.socket.connect=blocked
socket.socket.connect_ex=blocked
socket.create_connection=blocked
