#!/usr/bin/env python3
"""LunarBot Script 7: Communication Helper"""
import socket
import json

def send_command(host, port, command):
    \"\"\"Send command to remote robot\"\"\"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, port))
        s.send(command.encode())
        response = s.recv(1024).decode()
        s.close()
        return response
    except Exception as e:
        return f'Error: {str(e)}'

def send_json_command(host, port, command_dict):
    \"\"\"Send JSON command to robot\"\"\"
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect((host, port))
        s.send(json.dumps(command_dict).encode())
        response = s.recv(1024).decode()
        s.close()
        return json.loads(response)
    except Exception as e:
        return {'error': str(e)}

if __name__ == '__main__':
    print('Communication Helper initialized')
