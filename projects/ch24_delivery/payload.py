"""Simulated payload mechanism.

Stand-in for a real servo / electromagnet / drop hook. Replace
with hardware-specific code on a real drone (e.g. Pixhawk
auxiliary output via MAVSDK's ServoControl).
"""

import asyncio


class SimulatedPayload:
    def __init__(self):
        self.attached_id = None

    async def pickup(self, package_id: str):
        print(f'  [PAYLOAD] picking up {package_id}...')
        await asyncio.sleep(2.0)
        self.attached_id = package_id
        print(f'  [PAYLOAD] {package_id} secured')

    async def release(self):
        if self.attached_id is None:
            print('  [PAYLOAD] release called with no payload')
            return
        pid = self.attached_id
        print(f'  [PAYLOAD] releasing {pid}...')
        await asyncio.sleep(1.5)
        self.attached_id = None
        print(f'  [PAYLOAD] {pid} released')
