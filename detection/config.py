"""
RoadResQ - Accident Detection Configuration

Centralized configuration for sensor processing
and rule-based accident detection.
"""

# --------------------------------------------------
# ACCELEROMETER CONFIGURATION
# --------------------------------------------------

# Expected acceleration unit: m/s²
GRAVITY = 9.80665

# Minimum acceleration magnitude considered unusual.
# These are initial prototype thresholds, not validated
# real-world accident limits.
ACCELERATION_THRESHOLD = 20.0

# --------------------------------------------------
# GYROSCOPE CONFIGURATION
# --------------------------------------------------

# Expected angular velocity unit: rad/s
ANGULAR_VELOCITY_THRESHOLD = 3.0

# --------------------------------------------------
# DETECTION CONFIGURATION
# --------------------------------------------------

# Minimum number of unusual indicators required
# before flagging a potential accident.
MINIMUM_INDICATORS = 2

# Number of seconds used for analysing sensor data.
ANALYSIS_WINDOW_SECONDS = 3

# Cooldown period to prevent repeated alerts.
DETECTION_COOLDOWN_SECONDS = 30

# --------------------------------------------------
# DATA VALIDATION
# --------------------------------------------------

MINIMUM_VALID_SAMPLES = 5

MAXIMUM_ALLOWED_GAP_SECONDS = 2.0

# Minimum consecutive unusual readings required
MIN_CONSECUTIVE_EVENTS = 2