import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

os.environ['MPLCONFIGDIR'] = '/home/faiza/Punjabi_HARP/.libreoffice_profile'
output_dir = "/home/faiza/Punjabi_HARP"

# Plain style settings
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 9
plt.rcParams['axes.titlesize'] = 10
plt.rcParams['axes.labelsize'] = 9
plt.rcParams['figure.titlesize'] = 11

# -----------------------------------------------------------------------------
# Figure 2.1: Basic Reactive Navigation & Freezing Problem
# -----------------------------------------------------------------------------
def generate_figure_2_1():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), dpi=300)
    
    # Subplot A: DWA Velocity Space
    ax = axes[0]
    ax.set_title("(a) Safe Velocity Window (Fox et al. [3])", fontweight='bold', pad=10)
    ax.set_xlim(-0.2, 1.0)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Forward Speed $v$ (m/s)")
    ax.set_ylabel("Turning Rate $\omega$ (rad/s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Motor limits
    rect_vs = patches.Rectangle((0, -1.2), 0.8, 2.4, linewidth=1.5, edgecolor='#1f77b4', facecolor='#e1f5fe', alpha=0.4, label='Motor Limits')
    ax.add_patch(rect_vs)
    
    # Dynamic window
    rect_dw = patches.Rectangle((0.2, -0.6), 0.4, 1.2, linewidth=2, edgecolor='#d95f02', facecolor='#fee8c8', alpha=0.7, label='One-Step Window')
    ax.add_patch(rect_dw)
    
    # Collision limit
    v_obs = np.linspace(0.1, 0.75, 50)
    w_obs_pos = np.sqrt(np.maximum(0, 1.2**2 - (v_obs/0.6)**2)) * 0.9
    w_obs_neg = -w_obs_pos
    ax.plot(v_obs, w_obs_pos, 'r--', linewidth=1.5, label='Collision Zone')
    ax.plot(v_obs, w_obs_neg, 'r--', linewidth=1.5)
    
    # Chosen command
    ax.plot(0.45, 0.2, 'g*', markersize=12, label='Chosen $(v^*, \omega^*)$')
    ax.legend(loc='lower left', fontsize=7, framealpha=0.9)
    
    # Subplot B: Velocity Obstacle
    ax = axes[1]
    ax.set_title("(b) Velocity Obstacle (Fiorini & Shiller [4])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 2.0)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Relative Speed $v_x$ (m/s)")
    ax.set_ylabel("Relative Speed $v_y$ (m/s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Robot origin
    ax.plot(0, 0, 'ko', markersize=6)
    ax.text(0.05, -0.2, 'Robot', fontsize=8, fontweight='bold')
    
    # Obstacle velocity
    v_b = np.array([0.5, 0.4])
    ax.arrow(0, 0, v_b[0], v_b[1], head_width=0.06, head_length=0.08, fc='#7570b3', ec='#7570b3', linewidth=1.5)
    ax.text(0.2, 0.35, 'Obstacle Speed', color='#7570b3', fontsize=8, fontweight='bold')
    
    # Collision cone
    cone_x = [v_b[0], v_b[0] + 1.2, v_b[0] + 1.2, v_b[0]]
    cone_y = [v_b[1], v_b[1] + 0.9, v_b[1] - 0.7, v_b[1]]
    poly_cone = patches.Polygon(np.column_stack([cone_x, cone_y]), closed=True, edgecolor='#e41a1c', facecolor='#fbb4ae', alpha=0.5, label='Collision Cone')
    ax.add_patch(poly_cone)
    
    ax.plot(1.2, -0.4, 'go', markersize=8, label='Safe Speed')
    ax.plot(1.0, 0.5, 'rx', markersize=8, label='Crash Speed')
    ax.legend(loc='lower left', fontsize=7, framealpha=0.9)
    
    # Subplot C: Freezing Robot
    ax = axes[2]
    ax.set_title("(c) Freezing Robot (Trautman & Krause [5])", fontweight='bold', pad=10)
    ax.set_xlim(-1.5, 3.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Hallway X (m)")
    ax.set_ylabel("Hallway Y (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Walls
    ax.axhline(1.1, color='gray', linewidth=3)
    ax.axhline(-1.1, color='gray', linewidth=3)
    ax.text(-1.4, 1.2, 'Hallway Wall', fontsize=7, color='gray')
    
    # Robot
    ax.plot(0, 0, 'bs', markersize=10, label='Robot (Frozen)')
    ax.text(-0.3, -0.35, 'Speed = 0', color='blue', fontweight='bold', fontsize=8)
    
    # Pedestrians
    ped_coords = [(1.8, 0.4), (2.0, -0.5), (2.7, 0.1)]
    for idx, (px, py) in enumerate(ped_coords):
        ax.plot(px, py, 'ro', markersize=8)
        circle = patches.Circle((px, py), 0.65, edgecolor='red', facecolor='#fee0d2', linestyle='--', alpha=0.6)
        ax.add_patch(circle)
        ax.arrow(px, py, -0.4, -0.1 if py > 0 else 0.1, head_width=0.06, head_length=0.08, fc='red', ec='red')
        ax.text(px+0.1, py+0.1, f'Person {idx+1}', fontsize=8)
    
    ax.text(0.3, -0.9, 'All directions blocked!\nRobot freezes.', color='red', fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#ffcccc", ec="red"))
    ax.legend(loc='upper left', fontsize=7, framealpha=0.9)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_1_reactive_geometric.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.2: Timed Elastic Band (Social-TEB) Trajectory Optimization
# -----------------------------------------------------------------------------
def generate_figure_2_2():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), dpi=300)
    
    # Subplot A: Elastic Band Deformation
    ax = axes[0]
    ax.set_title("(a) Elastic Band Deformation (Rösmann et al. [6])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Hallway Distance (m)")
    ax.set_ylabel("Lateral Position (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Initial straight path
    ax.plot([0, 4.0], [0, 0], 'k--', alpha=0.4, label='Initial Global Path')
    
    # Dynamic Obstacle
    ax.plot(2.0, 0.0, 'ro', markersize=10, label='Moving Pedestrian')
    circle = patches.Circle((2.0, 0.0), 0.5, edgecolor='red', facecolor='#fee0d2', linestyle='--', alpha=0.5)
    ax.add_patch(circle)
    ax.arrow(2.0, 0.0, -0.4, 0.0, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Deformed Elastic Band Poses & Time Intervals
    x_nodes = np.array([0.0, 0.8, 1.5, 2.0, 2.5, 3.2, 4.0])
    y_nodes = np.array([0.0, 0.1, 0.6, 0.8, 0.6, 0.1, 0.0])
    
    ax.plot(x_nodes, y_nodes, 'g-', lw=2.5, label='Deformed TEB Trajectory')
    for xi, yi in zip(x_nodes, y_nodes):
        ax.plot(xi, yi, 'go', markersize=6)
    
    ax.text(1.0, 0.5, 'Optimized Poses $\mathbf{s}_i$\n& Time Intervals $\Delta T_i$', color='green', fontsize=8, fontweight='bold')
    ax.plot(0, 0, 'bs', markersize=9, label='Robot Start')
    ax.legend(loc='lower left', fontsize=7.5, framealpha=0.9)
    
    # Subplot B: Homotopy Classes (Distinct Passing Paths)
    ax = axes[1]
    ax.set_title("(b) Left vs. Right Passing Search (Rösmann [7, 8])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.8, 1.8)
    ax.set_xlabel("Hallway Distance (m)")
    ax.set_ylabel("Lateral Position (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Hallway walls
    ax.axhline(1.4, color='gray', linewidth=2)
    ax.axhline(-1.4, color='gray', linewidth=2)
    ax.text(-0.4, 1.5, 'Corridor Wall (1.8m)', fontsize=7, color='gray')
    
    # Pedestrian in center
    ax.plot(2.0, 0.0, 'ro', markersize=10, label='Approaching Person')
    ax.arrow(2.0, 0.0, -0.5, 0.0, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Left path (Class 1)
    x_p = np.linspace(0, 4, 30)
    y_left = 0.8 * np.exp(-((x_p - 2.0)**2)/0.8)
    ax.plot(x_p, y_left, color='#1f78b4', lw=2.5, label='Path 1: Pass on Left')
    
    # Right path (Class 2)
    y_right = -0.8 * np.exp(-((x_p - 2.0)**2)/0.8)
    ax.plot(x_p, y_right, color='#33a02c', lw=2.5, linestyle='-.', label='Path 2: Pass on Right (Selected)')
    
    ax.text(2.0, -1.2, 'Social-TEB evaluates both distinct\nroutes to avoid getting trapped', color='#33a02c', fontsize=8, fontweight='bold', ha='center',
            bbox=dict(boxstyle="round,pad=0.3", fc="#e8f5e9", ec="#33a02c"))
    
    ax.plot(0, 0, 'bs', markersize=9, label='Robot')
    ax.legend(loc='upper left', fontsize=7.5, framealpha=0.9)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_2_mppi_architecture.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.3: Regulated Pure Pursuit (Social-RPP) with Speed Regulation
# -----------------------------------------------------------------------------
def generate_figure_2_3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), dpi=300)
    
    # Subplot A: Pure Pursuit Lookahead Geometry
    ax = axes[0]
    ax.set_title("(a) Geometric Lookahead Arc (Coulter [9], Macenski [2])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Forward Distance (m)")
    ax.set_ylabel("Lateral Offset (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Global Path
    gx = np.linspace(0, 4.0, 50)
    gy = 0.5 * np.sin(0.8 * gx)
    ax.plot(gx, gy, 'k--', lw=2, label='Global Centerline Path')
    
    # Robot Position
    ax.plot(0, 0, 'bs', markersize=9, label='Robot Pose $(x, y, \\theta)$')
    
    # Lookahead Point
    lx, ly = gx[20], gy[20]
    ax.plot(lx, ly, 'ro', markersize=8, label='Lookahead Point $P(L)$')
    
    # Lookahead Distance Line
    ax.plot([0, lx], [0, ly], 'r:', lw=1.5, label='Lookahead Distance $L$')
    
    # Circular Arc
    arc_x = np.linspace(0, lx, 30)
    arc_y = (ly / (lx**2)) * (arc_x**2)
    ax.plot(arc_x, arc_y, 'b-', lw=2.5, label='Steering Arc (Curvature $\kappa$)')
    
    ax.text(1.0, -0.8, 'Steering Angle $\omega = 2 v \sin(\\alpha) / L$\n(Ultra-fast <1 ms calculation)', fontsize=8, fontweight='bold', color='#1565c0',
            bbox=dict(boxstyle="round,pad=0.3", fc="#e3f2fd", ec="#1565c0"))
    ax.legend(loc='upper left', fontsize=7.5, framealpha=0.9)
    
    # Subplot B: Social Velocity Scaling Rules
    ax = axes[1]
    ax.set_title("(b) Speed Regulation around Pedestrians (Helbing [10])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Hallway Distance (m)")
    ax.set_ylabel("Lateral Position (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Corridor with walking person
    ax.axhline(1.2, color='gray', lw=2)
    ax.axhline(-1.2, color='gray', lw=2)
    
    # Pedestrian
    ax.plot(2.5, 0.0, 'ro', markersize=9, label='Walking Pedestrian')
    ax.arrow(2.5, 0.0, -0.5, 0.0, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Slowdown zone
    circle_zone = patches.Circle((2.5, 0.0), 1.2, edgecolor='#e65100', facecolor='#ffe0b2', linestyle='--', alpha=0.5, label='Social Proximity Zone')
    ax.add_patch(circle_zone)
    
    # Speed profile along path
    ax.arrow(0.2, -0.6, 0.8, 0, head_width=0.08, head_length=0.1, fc='green', ec='green', lw=2)
    ax.text(0.5, -0.45, 'Full Speed (0.6 m/s)', fontsize=7.5, color='green', fontweight='bold')
    
    ax.arrow(1.5, -0.6, 0.4, 0, head_width=0.08, head_length=0.1, fc='orange', ec='orange', lw=2)
    ax.text(1.5, -0.45, 'Regulated Speed (0.2 m/s)', fontsize=7.5, color='#e65100', fontweight='bold')
    
    ax.text(2.5, -1.0, 'RPP smoothly slows down near people\nwithout jerky swerving (<2% CPU on Jetson)', fontsize=7.5, color='#bf360c', fontweight='bold', ha='center',
            bbox=dict(boxstyle="round,pad=0.3", fc="#fbe9e7", ec="#bf360c"))
    
    ax.legend(loc='upper left', fontsize=7.5, framealpha=0.9)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_3_prediction_gap.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.4: HARP 3-Pipeline Embedded Comparison & Test Scenarios
# -----------------------------------------------------------------------------
def generate_figure_2_4():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), dpi=300)
    
    # Subplot A: 3 Navigation Paradigms
    ax = axes[0]
    ax.set_title("(a) Three Embedded Navigation Paradigms in HARP", fontweight='bold', pad=10)
    ax.set_xlim(-0.2, 4.8)
    ax.set_ylim(-0.2, 4.2)
    ax.axis('off')
    
    boxes = [
        ("Pipeline A: Tuned DWB Baseline\n(Velocity-Space Sampling, 2-5 ms CPU)\nChecks immediate steering arcs within motor limits [2, 3]", 0.1, 2.8, "#ede7f6", "#512da8"),
        ("Pipeline B: Social-TEB Planner\n(Trajectory Graph Optimization, 8-15 ms CPU)\nDeforms paths & explores left/right passing routes [6, 7, 8]", 0.1, 1.4, "#e8f5e9", "#2e7d32"),
        ("Pipeline C: Social-RPP Planner\n(Regulated Geometric Tracking, <1 ms CPU)\nUltra-lightweight curvature & proximity speed scaling [2, 9, 10]", 0.1, 0.0, "#e1f5fe", "#0277bd"),
    ]
    
    for text, bx, by, bg_col, border_col in boxes:
        ax.text(bx+2.2, by+0.5, text, fontsize=8, ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.5", fc=bg_col, ec=border_col, lw=1.5))
        
    # Subplot B: 4 Standard Hallway Encounters
    ax = axes[1]
    ax.set_title("(b) Standard Hallway Test Encounters (Francis [12], Akhtyamov [11])", fontweight='bold', pad=10)
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2.5, 2.5)
    ax.axis('off')
    
    # Q1: 90 deg Crossing
    ax.text(-1.2, 2.2, "1. 90° Crossing Path", fontweight='bold', fontsize=8, color='#1565c0')
    ax.plot(-1.8, 1.5, 'bs', markersize=7)
    ax.arrow(-1.8, 1.5, 0.8, 0, head_width=0.08, head_length=0.1, fc='blue', ec='blue')
    ax.plot(-1.0, 0.9, 'ro', markersize=7)
    ax.arrow(-1.0, 0.9, 0, 0.8, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Q2: 180 deg Head-On
    ax.text(0.8, 2.2, "2. 180° Head-On Passing", fontweight='bold', fontsize=8, color='#1565c0')
    ax.plot(0.5, 1.4, 'bs', markersize=7)
    ax.arrow(0.5, 1.4, 0.8, 0, head_width=0.08, head_length=0.1, fc='blue', ec='blue')
    ax.plot(2.0, 1.4, 'ro', markersize=7)
    ax.arrow(2.0, 1.4, -0.8, 0, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Q3: Corridor Overtaking
    ax.text(-1.2, -0.2, "3. Corridor Overtaking", fontweight='bold', fontsize=8, color='#1565c0')
    ax.plot(-2.0, -0.9, 'bs', markersize=7)
    ax.arrow(-2.0, -0.9, 0.7, 0, head_width=0.08, head_length=0.1, fc='blue', ec='blue')
    ax.plot(-1.0, -0.9, 'ro', markersize=7)
    ax.arrow(-1.0, -0.9, 0.4, 0, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Q4: Doorway Bottleneck
    ax.text(0.8, -0.2, "4. Narrow Doorway (0.9m)", fontweight='bold', fontsize=8, color='#1565c0')
    ax.plot([1.2, 1.2], [-0.5, -1.0], 'k-', lw=3)
    ax.plot([1.2, 1.2], [-1.6, -2.1], 'k-', lw=3)
    ax.plot(0.5, -1.3, 'bs', markersize=7)
    ax.arrow(0.5, -1.3, 0.5, 0, head_width=0.08, head_length=0.1, fc='blue', ec='blue')
    ax.plot(1.9, -1.3, 'ro', markersize=7)
    ax.arrow(1.9, -1.3, -0.5, 0, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_4_experimental_design.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

if __name__ == "__main__":
    generate_figure_2_1()
    generate_figure_2_2()
    generate_figure_2_3()
    generate_figure_2_4()
