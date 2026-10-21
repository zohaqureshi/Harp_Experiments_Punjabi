import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

os.environ['MPLCONFIGDIR'] = '/home/faiza/Punjabi_HARP/.libreoffice_profile'
output_dir = "/home/faiza/Punjabi_HARP"

# Set style
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 9
plt.rcParams['axes.titlesize'] = 10
plt.rcParams['axes.labelsize'] = 9
plt.rcParams['figure.titlesize'] = 11

# -----------------------------------------------------------------------------
# Figure 2.1: Foundational Reactive & Geometric Avoidance
# -----------------------------------------------------------------------------
def generate_figure_2_1():
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), dpi=300)
    
    # Subplot A: DWA Velocity Space
    ax = axes[0]
    ax.set_title("(a) Dynamic Window Approach (Fox et al. [3])", fontweight='bold', pad=10)
    ax.set_xlim(-0.2, 1.0)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Linear Velocity $v$ (m/s)")
    ax.set_ylabel("Angular Velocity $\omega$ (rad/s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Admissible velocity space (outer box)
    rect_vs = patches.Rectangle((0, -1.2), 0.8, 2.4, linewidth=1.5, edgecolor='#1f77b4', facecolor='#e1f5fe', alpha=0.4, label='Permissible $V_s$')
    ax.add_patch(rect_vs)
    
    # Dynamic window (inner box)
    rect_dw = patches.Rectangle((0.2, -0.6), 0.4, 1.2, linewidth=2, edgecolor='#d95f02', facecolor='#fee8c8', alpha=0.7, label='Dynamic Window $V_d$')
    ax.add_patch(rect_dw)
    
    # Obstacle collision boundary curve
    v_obs = np.linspace(0.1, 0.75, 50)
    w_obs_pos = np.sqrt(np.maximum(0, 1.2**2 - (v_obs/0.6)**2)) * 0.9
    w_obs_neg = -w_obs_pos
    ax.plot(v_obs, w_obs_pos, 'r--', linewidth=1.5, label='Collision Limit $V_a$')
    ax.plot(v_obs, w_obs_neg, 'r--', linewidth=1.5)
    
    # Optimal chosen command
    ax.plot(0.45, 0.2, 'g*', markersize=12, label='Optimal $(v^*, \omega^*)$')
    ax.legend(loc='lower left', fontsize=7, framealpha=0.9)
    
    # Subplot B: Velocity Obstacle
    ax = axes[1]
    ax.set_title("(b) Velocity Obstacle (Fiorini & Shiller [4])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 2.0)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Relative Velocity $v_x$ (m/s)")
    ax.set_ylabel("Relative Velocity $v_y$ (m/s)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Robot and Obstacle origin
    ax.plot(0, 0, 'ko', markersize=6)
    ax.text(0.05, -0.2, 'Robot $A$', fontsize=8, fontweight='bold')
    
    # Obstacle velocity vector
    v_b = np.array([0.5, 0.4])
    ax.arrow(0, 0, v_b[0], v_b[1], head_width=0.06, head_length=0.08, fc='#7570b3', ec='#7570b3', linewidth=1.5)
    ax.text(0.2, 0.35, '$\mathbf{v}_B$', color='#7570b3', fontsize=9, fontweight='bold')
    
    # Collision cone centered at v_B
    cone_x = [v_b[0], v_b[0] + 1.2, v_b[0] + 1.2, v_b[0]]
    cone_y = [v_b[1], v_b[1] + 0.9, v_b[1] - 0.7, v_b[1]]
    poly_cone = patches.Polygon(np.column_stack([cone_x, cone_y]), closed=True, edgecolor='#e41a1c', facecolor='#fbb4ae', alpha=0.5, label='Collision Cone $VO_{A|B}$')
    ax.add_patch(poly_cone)
    
    # Admissible velocities
    ax.plot(1.2, -0.4, 'go', markersize=8, label='Permissible $\mathbf{v}_A \notin VO$')
    ax.plot(1.0, 0.5, 'rx', markersize=8, label='Forbidden $\mathbf{v}_A \in VO$')
    ax.legend(loc='lower left', fontsize=7, framealpha=0.9)
    
    # Subplot C: Freezing Robot Problem
    ax = axes[2]
    ax.set_title("(c) Freezing Robot Problem (Trautman & Krause [5])", fontweight='bold', pad=10)
    ax.set_xlim(-1.5, 3.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Corridor X (m)")
    ax.set_ylabel("Corridor Y (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Corridor walls
    ax.axhline(1.1, color='gray', linewidth=3)
    ax.axhline(-1.1, color='gray', linewidth=3)
    ax.text(-1.4, 1.2, 'Corridor Wall (1.8m Width)', fontsize=7, color='gray')
    
    # Robot trapped
    ax.plot(0, 0, 'bs', markersize=10, label='Robot (Deadlocked)')
    ax.text(-0.3, -0.35, '$v=0$', color='blue', fontweight='bold', fontsize=8)
    
    # Multiple pedestrians with conservative buffers
    ped_coords = [(1.8, 0.4), (2.0, -0.5), (2.7, 0.1)]
    for idx, (px, py) in enumerate(ped_coords):
        ax.plot(px, py, 'ro', markersize=8)
        circle = patches.Circle((px, py), 0.65, edgecolor='red', facecolor='#fee0d2', linestyle='--', alpha=0.6)
        ax.add_patch(circle)
        ax.arrow(px, py, -0.4, -0.1 if py > 0 else 0.1, head_width=0.06, head_length=0.08, fc='red', ec='red')
        ax.text(px+0.1, py+0.1, f'Ped {idx+1}', fontsize=8)
    
    ax.text(0.5, -0.9, 'No collision-free\nvelocity reachable!', color='red', fontsize=8, fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#ffcccc", ec="red"))
    ax.legend(loc='upper left', fontsize=7, framealpha=0.9)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_1_reactive_geometric.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.2: MPPI Architecture with Social Cost Field
# -----------------------------------------------------------------------------
def generate_figure_2_2():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=300)
    
    # Subplot A: MPPI Stochastic Trajectory Rollouts
    ax = axes[0]
    ax.set_title("(a) Stochastic Rollout Evaluation (Williams et al. [6])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("Local Forward Distance (m)")
    ax.set_ylabel("Lateral Offset (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # Robot origin
    ax.plot(0, 0, 'bs', markersize=10, label='Robot State $\mathbf{x}_0$')
    
    # Moving Pedestrian
    ax.plot(2.5, 0.2, 'ro', markersize=10, label='Pedestrian')
    ax.arrow(2.5, 0.2, -0.6, -0.2, head_width=0.08, head_length=0.1, fc='red', ec='red')
    
    # Sample rollouts (simulated noisy trajectories)
    np.random.seed(42)
    t = np.linspace(0, 4, 30)
    for k in range(35):
        noise = np.random.normal(0, 0.25, len(t))
        drift = 0.15 * (np.random.rand() - 0.5)
        curve = 0.4 * np.sin(0.8 * t) * (1 if k % 2 == 0 else -1) + drift * t + noise * 0.15
        if k == 0:
            ax.plot(t, curve, color='gray', alpha=0.3, linewidth=1, label='Sample Rollouts ($K=1000$)')
        else:
            ax.plot(t, curve, color='gray', alpha=0.3, linewidth=1)
            
    # Highlighted weighted optimal trajectory
    opt_t = np.linspace(0, 4, 40)
    opt_lat = -0.7 * np.exp(-((opt_t - 2.2)**2)/1.2) + 0.05 * opt_t
    ax.plot(opt_t, opt_lat, color='#006837', linewidth=3, label='MPPI Weighted Path $\mathbf{u}^*$')
    ax.legend(loc='lower left', fontsize=7.5, framealpha=0.9)
    
    # Subplot B: Social Costmap Field
    ax = axes[1]
    ax.set_title("(b) Asymmetric Social Force Proxemics (Helbing & Molnár [7])", fontweight='bold', pad=10)
    
    # 2D Gaussian Asymmetric Field
    x = np.linspace(-2, 2, 100)
    y = np.linspace(-2, 2, 100)
    X, Y = np.meshgrid(x, y)
    
    # Asymmetric: higher cost ahead of pedestrian (in direction of travel, say +x)
    sigma_ahead = 0.8
    sigma_behind = 0.4
    sigma_side = 0.5
    
    sigma_x = np.where(X > 0, sigma_ahead, sigma_behind)
    Z = np.exp(-(X**2 / (2 * sigma_x**2) + Y**2 / (2 * sigma_side**2)))
    
    c = ax.contourf(X, Y, Z, levels=15, cmap='YlOrRd', alpha=0.85)
    plt.colorbar(c, ax=ax, label='Social Discomfort Cost $C_{\mathrm{social}}$')
    
    ax.plot(0, 0, 'ko', markersize=8, label='Pedestrian Position')
    ax.arrow(0, 0, 0.7, 0, head_width=0.08, head_length=0.1, fc='blue', ec='blue', linewidth=2)
    ax.text(0.2, 0.15, 'Heading $\mathbf{v}_p$', color='blue', fontweight='bold', fontsize=8)
    
    ax.plot([0.45, 0.45], [-1.2, 1.2], 'k:', alpha=0.6)
    ax.text(0.5, -1.0, 'Personal Space (Hall)', fontsize=7, color='black')
    
    ax.set_xlabel("Relative Longitudinal Offset (m)")
    ax.set_ylabel("Relative Lateral Offset (m)")
    ax.legend(loc='upper left', fontsize=7.5, framealpha=0.9)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_2_mppi_architecture.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.3: Spatio-Temporal Prediction & J-ADE Disconnect
# -----------------------------------------------------------------------------
def generate_figure_2_3():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), dpi=300)
    
    # Subplot A: Spatio-Temporal Graph Architecture
    ax = axes[0]
    ax.set_title("(a) Spatio-Temporal Interaction Graph (Mohamed [8], Salzmann [9])", fontweight='bold', pad=10)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(-0.5, 3.5)
    ax.axis('off')
    
    # Time steps t-1, t, t+1
    time_labels = ["Time $t-1$", "Time $t$ (Current)", "Future $t+T$"]
    for i, t_lbl in enumerate(time_labels):
        ax.text(i*1.8 + 0.4, 3.2, t_lbl, fontsize=8.5, fontweight='bold', ha='center', bbox=dict(boxstyle="square,pad=0.2", fc="#eceff1", ec="none"))
        
    # Pedestrian Nodes
    # Ped 1 (top row)
    p1_nodes = [(0.4, 2.2), (2.2, 2.2), (4.0, 2.2)]
    # Ped 2 (bottom row)
    p2_nodes = [(0.4, 0.8), (2.2, 0.8), (4.0, 0.8)]
    
    for i in range(3):
        ax.plot(p1_nodes[i][0], p1_nodes[i][1], 'ro', markersize=14)
        ax.text(p1_nodes[i][0], p1_nodes[i][1], '$P_1$', color='white', fontsize=7, ha='center', va='center', fontweight='bold')
        
        ax.plot(p2_nodes[i][0], p2_nodes[i][1], 'bo', markersize=14)
        ax.text(p2_nodes[i][0], p2_nodes[i][1], '$P_2$', color='white', fontsize=7, ha='center', va='center', fontweight='bold')
        
    # Temporal Edges (horizontal)
    for i in range(2):
        ax.annotate('', xy=p1_nodes[i+1], xytext=p1_nodes[i], arrowprops=dict(arrowstyle="->", lw=2, color='red'))
        ax.annotate('', xy=p2_nodes[i+1], xytext=p2_nodes[i], arrowprops=dict(arrowstyle="->", lw=2, color='blue'))
        
    # Spatial Edges (vertical/cross interaction)
    for i in range(2):
        ax.annotate('', xy=p2_nodes[i], xytext=p1_nodes[i], arrowprops=dict(arrowstyle="<->", lw=1.5, ls='--', color='purple'))
        ax.text(p1_nodes[i][0]+0.1, 1.5, 'Spatial Edge', fontsize=7, color='purple', rotation=90, va='center')
        
    ax.text(2.2, 0.1, 'Temporal Graph Convolutions + Edge Weights $A_{ij}$', fontsize=8, ha='center', fontweight='bold', color='#37474f')
    
    # Subplot B: The J-ADE Disconnect
    ax = axes[1]
    ax.set_title("(b) Marginal ADE vs. Joint Multi-Agent Realism (Weng et al. [10])", fontweight='bold', pad=10)
    ax.set_xlim(-1.5, 2.5)
    ax.set_ylim(-1.5, 2.5)
    ax.set_xlabel("Global X (m)")
    ax.set_ylabel("Global Y (m)")
    ax.grid(True, linestyle='--', alpha=0.5)
    
    # True agents initial positions
    ax.plot(-1.0, 0.5, 'ro', markersize=8, label='Pedestrian 1 Start')
    ax.plot(0.5, -1.0, 'bo', markersize=8, label='Pedestrian 2 Start')
    
    # Marginal Best-of-N independent selections (colliding!)
    ax.plot([-1.0, 0.0, 1.0], [0.5, 0.5, 0.5], 'r--', linewidth=2, label='Best-of-N Sample $P_1$ (Colliding)')
    ax.plot([0.5, 0.5, 0.5], [-1.0, 0.0, 1.0], 'b--', linewidth=2, label='Best-of-N Sample $P_2$ (Colliding)')
    
    # Ghost collision point
    ax.plot(0.5, 0.5, 'kx', markersize=14, markeredgewidth=3, label='Ghost Collision $(x_1(t)=x_2(t))$')
    ax.text(0.65, 0.65, 'Independent Best-of-N\nyields mutually colliding\npredictions! (J-ADE Failure)', fontsize=7.5, color='darkred', fontweight='bold', bbox=dict(boxstyle="round,pad=0.3", fc="#ffebee", ec="red"))
    
    # Socially consistent joint paths
    ax.plot([-1.0, -0.2, 0.4, 1.2], [0.5, 0.8, 0.8, 0.5], 'g-', linewidth=2, label='Jointly Feasible Future (J-ADE)')
    ax.plot([0.5, 0.5, 0.5], [-1.0, -0.2, 1.0], 'c-', linewidth=2)
    
    ax.legend(loc='lower left', fontsize=7, framealpha=0.9)
    
    plt.tight_layout()
    fig_path = os.path.join(output_dir, "figure_2_3_prediction_gap.png")
    plt.savefig(fig_path, dpi=300)
    plt.close()
    print(f"Generated: {fig_path}")

# -----------------------------------------------------------------------------
# Figure 2.4: HARP Research Framework & Standardized Benchmarks
# -----------------------------------------------------------------------------
def generate_figure_2_4():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2), dpi=300)
    
    # Subplot A: Pipeline Decision Tree
    ax = axes[0]
    ax.set_title("(a) Baseline-First Progressive Decision Protocol", fontweight='bold', pad=10)
    ax.set_xlim(-0.2, 5.2)
    ax.set_ylim(-0.5, 4.5)
    ax.axis('off')
    
    # Boxes
    boxes = [
        ("Pipeline A: Tuned DWB Baseline\n(2D Costmap, Reactive)", 0.2, 3.2, "#ede7f6", "#512da8"),
        ("Pipeline B0: MPPI Controller Ablation\n(Geometric Costmap Only)", 0.2, 1.8, "#e1f5fe", "#0288d1"),
        ("Pipeline B1: Social Costmap Intervention\n(Proxemics + Heading Inflation)", 2.8, 1.8, "#e0f2f1", "#00796b"),
        ("Pipeline C0: Constant-Velocity Forecast\n(Linear Extrapolation Benchmark)", 0.2, 0.2, "#fff3e0", "#e65100"),
        ("Pipeline C1: Learned Spatio-Temporal\n(Social-STGCNN / Trajectron++)", 2.8, 0.2, "#fbe9e7", "#d84315"),
    ]
    
    for text, bx, by, bg_col, border_col in boxes:
        ax.text(bx+1.05, by+0.4, text, fontsize=7.5, ha='center', va='center', fontweight='bold',
                bbox=dict(boxstyle="round,pad=0.4", fc=bg_col, ec=border_col, lw=1.5))
        
    # Flow arrows
    ax.annotate('Empirical Failure\n(Late brake/freeze)', xy=(1.25, 2.7), xytext=(1.25, 3.2),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#512da8"), fontsize=7, ha='center', va='bottom')
    ax.annotate('Add Social Costs', xy=(2.8, 2.2), xytext=(2.3, 2.2),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#00796b"), fontsize=7, ha='center', va='bottom')
    ax.annotate('Crossing Failure', xy=(1.25, 1.1), xytext=(1.25, 1.8),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#e65100"), fontsize=7, ha='center', va='bottom')
    ax.annotate('Compare Learned', xy=(2.8, 0.6), xytext=(2.3, 0.6),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#d84315"), fontsize=7, ha='center', va='bottom')
    
    # Subplot B: Standardized Encounter Geometries (Francis et al. [12])
    ax = axes[1]
    ax.set_title("(b) Standardized Benchmark Geometries (Francis [12], Akhtyamov [11])", fontweight='bold', pad=10)
    ax.set_xlim(-2.5, 2.5)
    ax.set_ylim(-2.5, 2.5)
    ax.axis('off')
    
    # 4 Scenarios quadrants
    # Q1: 90 deg Crossing
    ax.text(-1.2, 2.2, "1. 90° Crossing Encounter", fontweight='bold', fontsize=8, color='#1565c0')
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
    ax.text(0.8, -0.2, "4. Doorway Bottleneck (0.9m)", fontweight='bold', fontsize=8, color='#1565c0')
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
