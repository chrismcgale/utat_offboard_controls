from setuptools import find_packages, setup

package_name = 'my_offboard_pkg'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='uas',
    maintainer_email='uas@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points= {
        'console_scripts': [
            'square_preprogrammed = my_offboard_pkg.square_preprogrammed:main',
            'square_runtime = my_offboard_pkg.square_runtime:main',
            'circle_preprogrammed = my_offboard_pkg.circle_preprogrammed:main',
            'interactive = my_offboard_pkg.interactive:main',
        ],
    },
)
