# PhysioCam - A Camera-Based Physics Simulator with Machine Learning

PhysioCam is a desktop application that leverages computer vision and machine learning to analyze the motion of real-world objects captured on camera. The system tracks objects, extracts their kinematic data, and generates corresponding physics graphs and mathematical equations.

## Features

*   **Video Input:** Capture live video or import existing video files.
*   **Object Tracking:**
    *   Automatic tracking using a pre-trained machine learning model.
    *   Manual tracking for precise control.
*   **Kinematic Data Extraction:** Calculates trajectory, velocity, and acceleration.
*   **Physics Analysis and Visualization:**
    *   Generates interactive graphs (position, velocity, acceleration, energy vs. time).
    *   Derives and displays mathematical equations of motion.

## Tech Stack

*   **Language:** Python 3.x
*   **GUI:** PyQt
*   **Computer Vision:** OpenCV
*   **Machine Learning:** TensorFlow / PyTorch
*   **Data Visualization:** Matplotlib / Plotly
*   **Numerical Computing:** NumPy, SciPy
