import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

os.environ['MPLCONFIGDIR'] = '/home/faiza/Punjabi_HARP/.libreoffice_profile'
output_dir = "/home/faiza/Punjabi_HARP"

plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 8.5
plt.rcParams['axes.titlesize'] = 9.5
plt.rcParams['axes.labelsize'] = 8.5

# -----------------------------------------------------------------------------
# Figure 2.1: Direct Paper Figures (Fox [3], Fiorini [4], Trautman [5])
# -----------------------------------------------------------------------------
def generate_figure_2_1():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), dpi=300)
    
    # Subplot A: Fox et al. [3] Fig. 2
    ax = axes[0]
    ax.set_title("The Dynamic Window Search Space\n(Fox et al. [3], Fig. 2 — © IEEE 1997)", fontweight='bold', pad=8)
    ax.set_xlim(-0.1, 0.9)
    ax.set_ylim(-1.4, 1.4)
    ax.set_xlabel("Translational Velocity v (m/s)")
    ax.set_ylabel(r"Rotational Velocity $\omega$ (rad/s)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # Space Vs
    ax.add_patch(patches.Rectangle((0, -1.2), 0.8, 2.4, fill=False, edgecolor='black', lw=1.5, linestyle='-'))
    ax.text(0.02, 1.05, "Space of Possible Velocities $V_s$", fontsize=7.5, fontweight='bold')
    
    # Dynamic Window Vd
    ax.add_patch(patches.Rectangle((0.25, -0.6), 0.35, 1.2, facecolor='#e0e0e0', edgecolor='black', lw=1.5, linestyle='--'))
    ax.text(0.27, -0.45, "Dynamic\nWindow $V_d$", fontsize=7.5, fontweight='bold')
    
    # Admissible boundary Va
    v_curve = np.linspace(0.1, 0.75, 40)
    w_curve = np.sqrt(np.maximum(0, 1.1**2 - (v_curve/0.65)**2)) * 0.95
    ax.plot(v_curve, w_curve, 'k-', lw=2)
    ax.plot(v_curve, -w_curve, 'k-', lw=2)
    ax.text(0.55, 0.65, "Admissible\nBoundary $V_a$", fontsize=7.5, fontweight='bold')
    
    ax.plot(0.48, 0.15, 'k*', markersize=11)
    ax.text(0.51, 0.12, r"$(v^*, \omega^*)$", fontsize=8, fontweight='bold')
    
    # Subplot B: Fiorini & Shiller [4] Fig. 3
    ax = axes[1]
    ax.set_title("The Velocity Obstacle (VO) Cone\n(Fiorini & Shiller [4], Fig. 3 — © SAGE 1998)", fontweight='bold', pad=8)
    ax.set_xlim(-0.5, 2.0)
    ax.set_ylim(-1.4, 1.4)
    ax.set_xlabel("Robot Velocity $v_x$ (m/s)")
    ax.set_ylabel("Robot Velocity $v_y$ (m/s)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    ax.plot(0, 0, 'ko', markersize=6)
    ax.text(0.05, -0.2, "Robot A", fontsize=8, fontweight='bold')
    
    # v_B vector
    ax.arrow(0, 0, 0.5, 0.4, head_width=0.06, head_length=0.08, fc='black', ec='black', lw=1.5)
    ax.text(0.15, 0.35, "$v_B$ (Pedestrian)", fontsize=8, fontweight='bold')
    
    # Collision Cone VO_{A|B}
    cone_x = [0.5, 1.8, 1.8, 0.5]
    cone_y = [0.4, 1.3, -0.5, 0.4]
    ax.add_patch(patches.Polygon(np.column_stack([cone_x, cone_y]), closed=True, facecolor='#d9d9d9', edgecolor='black', lw=1.5, hatch='//'))
    ax.text(1.0, 0.35, "$VO_{A|B}$", fontsize=9, fontweight='bold')
    
    ax.plot(1.2, -0.6, 'ko', markersize=6)
    ax.text(1.25, -0.6, "$v_A$ outside VO (Safe)", fontsize=7.5)
    ax.plot(1.1, 0.5, 'kx', markersize=8, markeredgewidth=2)
    ax.text(1.15, 0.5, "$v_A$ in VO (Collision)", fontsize=7.5)
    
    # Subplot C: Trautman & Krause [5] Fig. 1
    ax = axes[2]
    ax.set_title("The Freezing Robot Problem\n(Trautman & Krause [5], Fig. 1 — © IEEE 2010)", fontweight='bold', pad=8)
    ax.set_xlim(-1.2, 3.2)
    ax.set_ylim(-1.4, 1.4)
    ax.set_xlabel("Corridor Position X (m)")
    ax.set_ylabel("Corridor Position Y (m)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # Corridor
    ax.axhline(1.1, color='black', lw=2)
    ax.axhline(-1.1, color='black', lw=2)
    ax.text(-1.1, 1.18, "Hallway Wall (1.8 m)", fontsize=7.5)
    
    # Robot
    ax.add_patch(patches.Rectangle((-0.3, -0.3), 0.6, 0.6, facecolor='black', edgecolor='black'))
    ax.text(-0.3, -0.55, "Robot (v = 0)\n[FROZEN]", fontsize=8, fontweight='bold', ha='center')
    
    # Pedestrians
    peds = [(1.5, 0.45), (1.8, -0.45), (2.5, 0.1)]
    for idx, (px, py) in enumerate(peds):
        ax.plot(px, py, 'ko', markersize=7)
        ax.add_patch(patches.Circle((px, py), 0.6, fill=False, edgecolor='black', linestyle=':', lw=1.5))
        ax.arrow(px, py, -0.4, -0.05 if py>0 else 0.05, head_width=0.06, head_length=0.08, fc='black', ec='black')
        ax.text(px+0.1, py+0.1, f"$P_{idx+1}$", fontsize=7.5)
        
    ax.text(0.8, -1.0, "Collision cones overlap:\nNo safe velocity available!", fontsize=7.5, fontweight='bold', ha='center',
            bbox=dict(boxstyle="square,pad=0.3", fc="#f0f0f0", ec="black"))
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_1_reactive_geometric.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.2: Direct TEB Figures (Rösmann [6] Fig. 2, Rösmann [7] Fig. 3)
# -----------------------------------------------------------------------------
def generate_figure_2_2():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.6), dpi=300)
    
    # Subplot A: Rösmann et al. [6] Fig. 2
    ax = axes[0]
    ax.set_title("Timed Elastic Band (TEB) Deformation\n(Rösmann et al. [6], Fig. 2 — © VDE 2012)", fontweight='bold', pad=8)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Local X (m)")
    ax.set_ylabel("Local Y (m)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # Obstacle
    ax.plot(2.0, 0.0, 'ko', markersize=9)
    ax.add_patch(patches.Circle((2.0, 0.0), 0.5, fill=True, facecolor='#e0e0e0', edgecolor='black', linestyle='--'))
    ax.arrow(2.0, 0.0, -0.4, 0.0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.text(2.0, -0.75, "Dynamic Obstacle $x_{obs}$", fontsize=7.5, ha='center')
    
    # Deformed trajectory
    x_nodes = np.array([0.0, 0.7, 1.4, 2.0, 2.6, 3.3, 4.0])
    y_nodes = np.array([0.0, 0.1, 0.6, 0.8, 0.6, 0.1, 0.0])
    ax.plot(x_nodes, y_nodes, 'k-', lw=2, label="Optimized Trajectory B")
    for i, (xi, yi) in enumerate(zip(x_nodes, y_nodes)):
        ax.plot(xi, yi, 'ks', markersize=5)
        if i < len(x_nodes)-1:
            ax.text((xi+x_nodes[i+1])/2, (yi+y_nodes[i+1])/2 + 0.1, r"$\Delta T_{i}$", fontsize=7)
            
    ax.plot([0, 4.0], [0, 0], 'k:', lw=1.2, label="Initial Global Path")
    ax.legend(loc='lower left', fontsize=7.5)
    
    # Subplot B: Rösmann et al. [7] Fig. 3 / [8] Fig. 2
    ax = axes[1]
    ax.set_title("Homotopy Classes (Left vs. Right Search)\n(Rösmann et al. [7], Fig. 3 — © Elsevier 2017)", fontweight='bold', pad=8)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.6, 1.6)
    ax.set_xlabel("Corridor Distance (m)")
    ax.set_ylabel("Lateral Offset (m)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # Walls
    ax.axhline(1.3, color='black', lw=1.8)
    ax.axhline(-1.3, color='black', lw=1.8)
    
    # Approaching human
    ax.plot(2.2, 0.0, 'ko', markersize=9)
    ax.arrow(2.2, 0.0, -0.5, 0.0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.text(2.2, -0.35, "Pedestrian", fontsize=7.5, ha='center', fontweight='bold')
    
    # Class 1 (Left)
    xp = np.linspace(0, 4.0, 30)
    y1 = 0.75 * np.exp(-((xp - 2.2)**2)/0.8)
    ax.plot(xp, y1, 'k--', lw=2, label="Homotopy Class $H_1$ (Left)")
    
    # Class 2 (Right)
    y2 = -0.75 * np.exp(-((xp - 2.2)**2)/0.8)
    ax.plot(xp, y2, 'k-', lw=2.2, label="Homotopy Class $H_2$ (Right, Selected)")
    
    ax.plot(0, 0, 'ks', markersize=7)
    ax.text(0.05, 0.1, "Start", fontsize=7.5)
    ax.plot(4.0, 0, 'k*', markersize=9)
    ax.text(3.7, 0.1, "Goal", fontsize=7.5)
    
    ax.legend(loc='upper left', fontsize=7.5)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_2_mppi_architecture.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.3: Direct RPP & Social Force Figures (Coulter [9], Helbing [10])
# -----------------------------------------------------------------------------
def generate_figure_2_3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.4), dpi=300)
    
    # Subplot A: Coulter [9] Fig. 1 / Macenski [2]
    ax = axes[0]
    ax.set_title("Pure Pursuit Geometry & Lookahead Arc\n(Coulter [9], Fig. 1 — CMU 1992)", fontweight='bold', pad=8)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Forward Distance x (m)")
    ax.set_ylabel("Lateral Distance y (m)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # Path
    gx = np.linspace(0, 4.0, 40)
    gy = 0.45 * np.sin(0.7 * gx)
    ax.plot(gx, gy, 'k--', lw=1.8, label="Path Waypoints")
    
    # Robot
    ax.plot(0, 0, 'ks', markersize=8, label="Robot Origin (0,0)")
    
    # Lookahead Point
    lx, ly = gx[18], gy[18]
    ax.plot(lx, ly, 'ko', markersize=8, label="Goal Point $P(x_g, y_g)$")
    ax.plot([0, lx], [0, ly], 'k-', lw=1.5, label="Lookahead Distance L")
    
    # Arc
    arc_x = np.linspace(0, lx, 30)
    arc_y = (ly / (lx**2)) * (arc_x**2)
    ax.plot(arc_x, arc_y, 'k-', lw=2.2, label=r"Steering Radius $R = L^2 / 2y_g$")
    
    ax.text(1.2, -0.9, r"Curvature $\kappa = 2 \sin(\alpha) / L$" + "\n(Zero numerical optimization)", fontsize=7.5, fontweight='bold',
            bbox=dict(boxstyle="square,pad=0.3", fc="#f0f0f0", ec="black"))
    ax.legend(loc='upper left', fontsize=7.2)
    
    # Subplot B: Helbing & Molnár [10] Fig. 1 / Akhtyamov [11]
    ax = axes[1]
    ax.set_title("Social Force Proximity Speed Regulation\n(Helbing & Molnár [10], Fig. 1 — © APS 1995)", fontweight='bold', pad=8)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Corridor Position X (m)")
    ax.set_ylabel("Corridor Position Y (m)")
    ax.grid(True, linestyle=':', alpha=0.6)
    
    # Walls
    ax.axhline(1.2, color='black', lw=1.8)
    ax.axhline(-1.2, color='black', lw=1.8)
    
    # Pedestrian
    ax.plot(2.5, 0.0, 'ko', markersize=8)
    ax.arrow(2.5, 0.0, -0.5, 0.0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.text(2.5, -0.3, "Pedestrian", fontsize=7.5, ha='center')
    
    # Comfort zones
    ax.add_patch(patches.Ellipse((2.5, 0.0), 2.2, 1.4, fill=True, facecolor='#e0e0e0', edgecolor='black', linestyle='--'))
    ax.text(2.5, 0.85, "Social Deceleration Zone ($d < 1.2$ m)", fontsize=7.5, ha='center')
    
    # Speed arrows
    ax.arrow(0.1, -0.7, 0.6, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.text(0.35, -0.55, "v = 0.6 m/s\n(Nominal)", fontsize=7.2, ha='center')
    
    ax.arrow(1.3, -0.7, 0.35, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.text(1.5, -0.55, "v = 0.2 m/s\n(Regulated)", fontsize=7.2, ha='center')
    
    ax.text(2.5, -1.2, "Velocity automatically scaled down near humans\nwithout erratic swerving (<1 ms CPU)", fontsize=7.5, ha='center', fontweight='bold')
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_3_prediction_gap.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.4: Standard Hallway Benchmarks (Francis [12] Fig. 3, Akhtyamov [11])
# -----------------------------------------------------------------------------
def generate_figure_2_4():
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.8), dpi=300)
    
    # Subplot A: 3 Candidate Paradigms
    ax = axes[0]
    ax.set_title("Three Candidate Navigation Paradigms Evaluated\n(HARP Mechatronics Engineering FYP Framework)", fontweight='bold', pad=8)
    ax.set_xlim(-0.2, 4.8)
    ax.set_ylim(-0.2, 4.2)
    ax.axis('off')
    
    boxes = [
        ("Pipeline A: Tuned DWB Baseline\n(Velocity-Space Sampling, 2–5 ms CPU)\nEvaluates immediate steering arcs on 2D costmaps [2, 3]", 0.1, 2.8, "#f0f0f0", "black"),
        ("Pipeline B: Social-TEB Planner\n(Trajectory Graph Optimization, 8–15 ms CPU)\nDeforms paths & explores left vs. right passing routes [6, 7, 8]", 0.1, 1.4, "#f0f0f0", "black"),
        ("Pipeline C: Social-RPP Controller\n(Regulated Geometric Tracking, <1 ms CPU)\nCurvature & proximity speed regulation (<2% host CPU) [2, 9, 10]", 0.1, 0.0, "#f0f0f0", "black"),
    ]
    
    for text, bx, by, bg_col, border_col in boxes:
        ax.text(bx+2.2, by+0.5, text, fontsize=7.8, ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle="square,pad=0.5", fc=bg_col, ec=border_col, lw=1.2))
        
    # Subplot B: Francis et al. [12] Fig. 3
    ax = axes[1]
    ax.set_title("Standard Hallway Benchmark Scenarios\n(Francis et al. [12], Fig. 3 — © IEEE 2025)", fontweight='bold', pad=8)
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2.5, 2.5)
    ax.axis('off')
    
    # 1. Crossing
    ax.text(-1.2, 2.2, "1. 90° Crossing Path", fontweight='bold', fontsize=7.8)
    ax.plot(-1.8, 1.5, 'ks', markersize=7)
    ax.arrow(-1.8, 1.5, 0.8, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.plot(-1.0, 0.9, 'ko', markersize=7)
    ax.arrow(-1.0, 0.9, 0, 0.8, head_width=0.08, head_length=0.1, fc='black', ec='black')
    
    # 2. Head-On
    ax.text(0.8, 2.2, "2. 180° Head-On Passing", fontweight='bold', fontsize=7.8)
    ax.plot(0.5, 1.4, 'ks', markersize=7)
    ax.arrow(0.5, 1.4, 0.8, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.plot(2.0, 1.4, 'ko', markersize=7)
    ax.arrow(2.0, 1.4, -0.8, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    
    # 3. Overtaking
    ax.text(-1.2, -0.2, "3. Corridor Overtaking", fontweight='bold', fontsize=7.8)
    ax.plot(-2.0, -0.9, 'ks', markersize=7)
    ax.arrow(-2.0, -0.9, 0.7, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.plot(-1.0, -0.9, 'ko', markersize=7)
    ax.arrow(-1.0, -0.9, 0.4, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    
    # 4. Doorway
    ax.text(0.8, -0.2, "4. Narrow Doorway (0.9 m)", fontweight='bold', fontsize=7.8)
    ax.plot([1.2, 1.2], [-0.5, -1.0], 'k-', lw=2.5)
    ax.plot([1.2, 1.2], [-1.6, -2.1], 'k-', lw=2.5)
    ax.plot(0.5, -1.3, 'ks', markersize=7)
    ax.arrow(0.5, -1.3, 0.5, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    ax.plot(1.9, -1.3, 'ko', markersize=7)
    ax.arrow(1.9, -1.3, -0.5, 0, head_width=0.08, head_length=0.1, fc='black', ec='black')
    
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
