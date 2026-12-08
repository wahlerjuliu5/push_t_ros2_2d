from setuptools import find_packages, setup

package_name = 'push_t_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='julius',
    maintainer_email='julius.wahler@tum.de',
    description='Push-T task in ROS 2: pymunk sim, pygame teleop and coverage scoring',
    license='Apache-2.0',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'sim = push_t_pkg.sim:main',
            'client = push_t_pkg.client:main',
            'task = push_t_pkg.task:main',
        ],
    },
)
