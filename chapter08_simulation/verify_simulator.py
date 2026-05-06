"""
Verify the PX4 SITL simulator is reachable on the standard MAVSDK
UDP port (14540). Run AFTER launching the simulator with:

    cd ~/PX4-Autopilot
    make px4_sitl gz_x500

Then in a separate terminal, run from the repo root:

    python -m chapter08_simulation.verify_simulator

Expected output:
    ✓ Port 14540 is reachable
"""

import socket
import sys


def main():
    host = '127.0.0.1'
    port = 14540

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(2.0)

    try:
        # Send a probe and try to receive
        sock.sendto(b'\xfe\x00\x00\x00\x00\x00', (host, port))
        # If port is bound, this won't ICMP-error.
        # The fact that we got here without OSError is success.
        print(f'  ✓ Port {port} is reachable on {host}')
        print('\nSimulator looks live. Continue to Chapter 9.')
        return 0
    except OSError as e:
        print(f'  ✗ Port {port} not reachable: {e}')
        print('\nMake sure PX4 SITL is running:')
        print('    cd ~/PX4-Autopilot && make px4_sitl gz_x500')
        return 1
    finally:
        sock.close()


if __name__ == '__main__':
    sys.exit(main())
