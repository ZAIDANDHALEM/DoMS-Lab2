from setuptools import find_packages, setup

package_name = 'arm_hardware_bridge'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Zaid El-Sayed',
    maintainer_email='zaid@example.com',
    description='Sends joint trajectories to servo motors over USB serial',
    license='MIT',
    entry_points={
        'console_scripts': [
            'serial_bridge = arm_hardware_bridge.serial_bridge:main',
        ],
    },
)
