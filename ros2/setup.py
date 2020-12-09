from setuptools import setup

package_name = 'objectrecognition'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Ryan Mukherjee',
    maintainer_email='ryan.mukherjee@jhuapl.edu',
    description='Receive and publish object detections',
    license='Apache 2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'relay = objectrecognition.objectRecognitionRelay:main',
            'recognition_local = objectrecognition.objectRecognitionLocal:main',
        ],
    },
)
