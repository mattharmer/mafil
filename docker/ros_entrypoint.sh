#!/bin/bash
set -e

# ROS 2 Foxy is optional. The original experiment sourced it here; the
# python image used for the voice menu does not include ROS, so skip
# quietly when the setup file is missing.
if [ -f /opt/ros/foxy/setup.bash ]; then
  # shellcheck disable=SC1091
  source "/opt/ros/foxy/setup.bash"
fi

exec "$@"
