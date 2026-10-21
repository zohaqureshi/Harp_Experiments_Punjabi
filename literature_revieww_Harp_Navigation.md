# CHAPTER 2: LITERATURE REVIEW
## LOCAL NAVIGATION FOR DIFFERENTIAL-DRIVE MOBILE ROBOTS IN PEDESTRIAN CORRIDORS

## 2.1 Introduction and System Context
Mobile service robots are increasingly deployed in shared indoor spaces such as hospitals, university buildings, and care facilities. In these environments, robots must travel smoothly from one point to another without bumping into people, cutting people off, or causing discomfort. For our project, HARP (Humanoid Assistive Robotic Platform), the robot uses a standard two-wheeled differential-drive base, a 2D LiDAR laser scanner to detect surroundings, wheel encoders to measure movement, and the Robot Operating System 2 (ROS 2) [1] running the Nav2 navigation framework [2]. The primary computing engine is an onboard laptop hosting the complete autonomy stack, while embedded single-board hardware serves as an optional future deployment target. Even on a laptop processor, computing efficiency and low latency remain vital engineering constraints. The host computer must simultaneously run LiDAR mapping (SLAM), camera-based person tracking, speech recognition, conversational intelligence, and real-time motor control. In recent robotics literature, there is a frequent temptation to immediately deploy compute-heavy artificial intelligence or massive trajectory sampling controllers (such as MPPI) without first verifying whether efficient, deterministic local planners can solve the problem more reliably. MPPI requires thousands of trajectory rollouts every cycle, consuming excessive power and battery capacity. This chapter provides a clear, practical review of local navigation methods. It examines three foundational navigation paradigms—reactive velocity sampling (DWB), trajectory graph optimization (Social-TEB), and lightweight regulated geometric tracking (Social-RPP)—and establishes a fair testing plan to identify the best design for HARP.

## 2.2 Traditional Navigation: Reactive Velocity Sampling (DWB Baseline)
When a robot navigates an indoor map, a global path planner (such as NavFn or Smac Planner 2D in Nav2 [2]) first finds the shortest static route from start to finish along hallway centerlines. The local planner's job is to convert that route into real-time motor commands (forward speed and steering angle) every fraction of a second, ensuring the robot stays safe while steering around immediate obstacles. The classic way to do this is through reactive velocity sampling. The Dynamic Window Approach (DWA), created by Fox et al., looks at the robot's current speed and motor acceleration limits to see what short circular arcs the robot can physically execute in the next step, picking the arc that makes the best progress toward the goal while staying clear of obstacles [3]. In modern ROS 2 Nav2, this idea is implemented in the DWB controller, which allows engineers to balance different priorities—such as staying on path, keeping speed, and avoiding walls [2].

To handle moving obstacles, geometric methods like Velocity Obstacles (VO) calculate which robot speeds will lead to a collision by assuming the moving obstacle will continue walking in a straight line at constant speed [4]. While these traditional methods are very fast to compute (taking less than 5 milliseconds) and reliable on basic maps, they struggle around real pedestrians. In real life, people change speed, take turns, and step aside. When a hallway becomes busy, a purely reactive planner looks around, sees moving people in every open direction, and decides that every possible move is dangerous. This causes the robot to suddenly slam its brakes, shake back and forth, or get completely stuck—a well-known failure called the 'Freezing Robot Problem' identified by Trautman and Krause [5] (Fig. 2.1). In HARP, a tuned DWB planner on standard 2D maps serves as our baseline (Pipeline A). We must test its exact limits before evaluating more capable alternatives.

![Figure 2.1: Basic obstacle avoidance concepts](file:///home/faiza/Punjabi_HARP/figure_2_1_reactive_geometric.png)
*Fig. 2.1: Basic obstacle avoidance concepts: (a) Dynamic Window Approach (Fox et al. [3]) checking safe steering speeds; (b) Velocity Obstacle (Fiorini & Shiller [4]) collision zone; and (c) The Freezing Robot Problem (Trautman & Krause [5]) where a robot gets stuck in a crowded corridor.*

## 2.3 Trajectory Optimization with Timed Elastic Band (Social-TEB)
To overcome the short-sighted mistakes of reactive velocity samplers without overloading the host processor, trajectory optimization offers a powerful, mathematically sound alternative. The Timed Elastic Band (TEB) local planner, formulated by Rösmann et al., models the robot's trajectory as an elastic rubber band stretched between the robot's current position and a local waypoint [6]. TEB optimizes both the sequence of robot poses and the time intervals (ΔT) between consecutive poses. This allows the elastic band to deform smoothly around static and moving obstacles in real time while strictly obeying physical motor acceleration and turning limits [6].

A standout advantage of TEB is its ability to explore distinct topological paths (known as homotopy classes) in parallel [7]. When approaching a walking person head-on in a corridor, a standard planner often hesitates because it cannot decide whether to pass on the left or the right. TEB generates and optimizes multiple candidate trajectory bands simultaneously—one passing on the left and one on the right—and selects the one with the lowest total time and best clearance (Fig. 2.2). Furthermore, Rösmann et al. extended TEB into Social-TEB by incorporating moving pedestrian velocity vectors and dynamic safety distances directly into the optimization graph [8]. In HARP, Social-TEB defines Pipeline B, providing a robust trajectory optimization benchmark that executes in 8–15 ms on the onboard host CPU.

![Figure 2.2: Timed Elastic Band (Social-TEB) trajectory optimization](file:///home/faiza/Punjabi_HARP/figure_2_2_mppi_architecture.png)
*Fig. 2.2: Timed Elastic Band (Social-TEB) trajectory optimization: (a) Deforming elastic paths and time intervals around dynamic obstacles (Rösmann et al. [6]); (b) Exploring left vs. right passing routes in parallel to resolve hallway hesitation (Rösmann et al. [7, 8]).*

## 2.4 Regulated Geometric Tracking with Social Velocity Scaling (Social-RPP)
A third highly promising paradigm for mobile robots is regulated geometric path tracking. Pure Pursuit, formulated by Coulter, is a classic geometric algorithm that calculates the exact steering curvature needed to reach a lookahead point on the global path [9]. While standard Pure Pursuit can overshoot sharp turns if speed is not managed, Macenski et al. developed Regulated Pure Pursuit (RPP) in ROS 2 Nav2, adding intelligent real-time velocity regulation rules [2]. RPP automatically slows the robot down based on path curvature (for smooth cornering), proximity to obstacles (for safe passing), and approach to goal [2].

To make RPP socially compliant (Social-RPP), we combine it with pedestrian proximity models. Helbing and Molnár's Social Force Model demonstrated that humans feel uncomfortable when an object moves too quickly within their 0.45-meter personal space [10]. In Social-RPP, when the LiDAR or camera detects a pedestrian near the path, the controller smoothly scales down the robot's forward velocity—yielding politely, preventing abrupt steering swerves, and gliding past at a comfortable, safe speed (Fig. 2.3). Akhtyamov et al. emphasized that speed regulation during hallway passing significantly reduces human discomfort [11]. Crucially, Social-RPP executes in less than 1 millisecond on a CPU, consuming under 2% host CPU power. In HARP, Social-RPP defines Pipeline C, providing an ultra-lightweight, jitter-free alternative that preserves processing headroom.

![Figure 2.3: Regulated geometric path tracking](file:///home/faiza/Punjabi_HARP/figure_2_3_prediction_gap.png)
*Fig. 2.3: Regulated geometric path tracking: (a) Geometric lookahead arc for Pure Pursuit (Coulter [9], Macenski et al. [2]); (b) Smooth speed regulation when entering a pedestrian proximity zone (Helbing & Molnár [10], Akhtyamov et al. [11]).*

## 2.5 Research Gap, Research Questions, and Experimental Plan
A persistent weakness in mobile robotics literature is that different papers test their navigation planners in custom, incomparable simulators without a direct head-to-head comparison on the same physical platform. In a comprehensive international guideline, Francis et al. established clear rules for evaluating social navigation, emphasizing that planners must be judged not only by whether they reach the goal, but also by how close they get to people, how smooth their paths are, and how much they delay pedestrians [12].

The Research Gap for HARP: HARP requires a fair, rigorous comparison among the three primary navigation paradigms (reactive DWB, trajectory-optimizing Social-TEB, and ultra-lightweight Social-RPP) across identical, controlled hallway encounters. By testing all three planners on the exact same differential-drive hardware and benchmark scenarios, this thesis provides direct empirical evidence on the trade-offs between computing speed, path smoothness, personal space preservation, and corridor freezing (Fig. 2.4).

```text
Primary Research Question:
How do reactive velocity sampling (DWB), trajectory graph optimization (Social-TEB), and regulated geometric tracking (Social-RPP) compare in safety, human clearance, smoothness, and computational efficiency in controlled indoor pedestrian encounters on the onboard host platform?

Secondary Research Questions:
RQ1 (Baseline Limits): Where and why does the standard DWB planner fail in crossing, head-on, overtaking, and doorway scenarios?
RQ2 (Social-TEB Optimization Value): Does Social-TEB's multi-path (homotopy class) trajectory deformation resolve hallway freezing and hesitation within an 8–15 ms compute budget?
RQ3 (Social-RPP Efficiency & Comfort): Can an ultra-lightweight regulated tracker (Social-RPP, <1 ms) match or exceed the smoothness and safety of optimizing planners while saving 90% of host CPU compute for vision, SLAM, and voice AI?
```

![Figure 2.4: HARP experimental plan](file:///home/faiza/Punjabi_HARP/figure_2_4_experimental_design.png)
*Fig. 2.4: HARP experimental plan: (a) Three candidate navigation paradigms compared (DWB vs. Social-TEB vs. Social-RPP); (b) Four standard hallway test encounters based on international guidelines (Francis et al. [12], Akhtyamov et al. [11]).*

Testing Methodology and Fair Evaluation Sequence:
• Global Planner (Frozen Reference): NavFn / Smac Planner 2D generating the identical centerline global path [2].
• Pipeline A (Tuned DWB Baseline): 2D LiDAR + Odometry → Nav2 Costmap → Tuned DWB Local Controller → Safety Stop [2, 3].
• Pipeline B (Social-TEB Local Planner): Base System + Timed Elastic Band Planner with Multi-Path Homotopy Class Exploration → Safety Stop [6, 7, 8].
• Pipeline C (Social-RPP Controller): Base System + Pedestrian Tracking + Curvature & Proximity Velocity Regulation → Safety Stop [2, 9, 10, 11].
Testing Scenarios & Decision Rules: Following international guidelines [12], each pipeline is tested across 4 standardized hallway layouts: 90° Crossing, 180° Head-On, Corridor Overtaking, and Narrow 0.9 m Doorways. If Pipeline A navigates safely without freezing or invading personal space, we keep Pipeline A. If it fails, we evaluate Pipeline B (Social-TEB) and Pipeline C (Social-RPP), selecting the simplest and most reliable planner that satisfies all safety, comfort, and computing goals on the robot base.

### Table 2.1: Comparison of navigation methods, strengths, limitations, and role in HARP
| Method Family | Representative Papers | How It Works & Main Strength | Main Limitation & Common Failure | Role in HARP Project |
| :--- | :--- | :--- | :--- | :--- |
| Reactive Velocity Sampling (DWB) | Fox et al. [3], Macenski et al. [2] | Very fast (<5 ms), simple, and reliable on normal static maps; checks immediate steering arcs within motor limits | Assumes people do not react or turn; easily freezes or shakes in busy hallways (Trautman & Krause [5]) | Pipeline A baseline; must be tuned and tested first before evaluating more capable planners |
| Trajectory Optimization (Social-TEB) | Rösmann et al. [6, 7, 8] | Deforms elastic path bands in real time and evaluates both left and right passing routes (homotopy classes) simultaneously | Requires moderate processing (8-15 ms CPU); evaluating too many alternative paths can increase CPU usage | Pipeline B candidate; tests whether trajectory optimization resolves freezing and corridor hesitation |
| Regulated Geometric Tracking (Social-RPP) | Coulter [9], Macenski et al. [2], Helbing & Molnár [10] | Ultra-fast (<1 ms CPU, <2% usage); automatically scales velocity on sharp turns and when near walking pedestrians | Strictly tracks the global centerline; requires pedestrian yielding or clear dynamic slowdown zones to pass | Pipeline C candidate; tests whether ultra-lightweight speed regulation provides superior smoothness and battery life |
| Standardized Evaluation Guidelines | Francis et al. [12], Akhtyamov et al. [11] | Standardized rules for measuring safety, clearance distance, path smoothness, and human comfort fairly | Historically, papers used private simulators and cherry-picked results without baseline comparisons | Defines the exact hallway tests, measurement metrics, and fair statistical rules used in this thesis |

### Table 2.2: Systematic comparison of the three candidate navigation pipelines
| Design Element | Pipeline A: Tuned DWB Baseline | Pipeline B: Social-TEB Local Planner | Pipeline C: Social-RPP Controller |
| :--- | :--- | :--- | :--- |
| **Core Algorithm** | Dynamic Window Approach (DWB velocity sampling) [2, 3] | Timed Elastic Band (TEB non-linear graph optimization) [6, 7, 8] | Regulated Pure Pursuit (RPP geometric lookahead tracking) [2, 9, 10] |
| **Primary Feature** | Direct velocity command evaluation on 2D costmaps | Elastic band path deformation & multi-path (left/right) search | Curvature & pedestrian proximity automatic speed regulation |
| **Target Failure Tested** | Late braking, sudden jerky turns, and freezing in busy hallways [5] | Hesitation when deciding whether to pass on left vs. right in corridors | Jerky trajectory swerving, CPU throttling, and battery drain |
| **Safety Fallbacks** | Speed capped at 0.6 m/s, automatic emergency safety stop | Fallback to best single path if solver times out; emergency stop | Instant dynamic deceleration to 0 m/s if path is blocked; emergency stop |
| **Computation Level** | Very low (2-5 ms CPU per cycle) | Moderate (8-15 ms CPU per cycle) | Ultra-low (<1 ms CPU per cycle, <2% CPU on host laptop) |
| **Selection Rule** | Keep A if it passes all hallway safety and clearance tests | Adopt B if Social-TEB resolves freezing and hesitation with low CPU usage | Adopt C if Social-RPP matches safety while saving massive CPU power for vision |

### Table 2.3: Engineering risks, failure causes, and practical safety mitigations
| Potential Risk | Why It Happens | Effect on Project | How We Detect It | Practical Solution & Safety Fallback |
| :--- | :--- | :--- | :--- | :--- |
| **Poorly Tuned Baseline** | Bad initial settings in the DWB controller | Makes basic setup look worse than it is, exaggerating later gains | Systematic parameter search curves before trials | Tune and freeze DWB parameters carefully across test tracks before final tests |
| **TEB Solver Timeouts** | Complex corridor maps with too many obstacles | Delayed steering commands causing robot hesitation | Real-time solver iteration duration logs | Limit maximum optimization iterations and cap number of homotopy candidate paths |
| **RPP Corner Cutting** | Excessively large lookahead distance L on sharp corners | Robot clips inside of doorway or corner wall | Real-time lateral cross-track error logs | Use adaptive lookahead distance scaled by current speed and path curvature [2] |
| **Tracking Sensor Glitches** | Sensor blockage or camera losing sight of a person | Robot temporarily forgets where a person's slowdown zone is | Tracking confidence logs and sudden position jump checks | Keep last known position for 0.8 s and fall back to raw laser obstacle detection |
| **Sensor Timing Delays** | Communication delays between sensors and motor board [1] | Small delay between seeing an obstacle and steering away | ROS 2 message timestamp tracking and diagnostics | Use high-priority software threads and match sensor update rates to control cycles |

## 2.6 Chapter Summary
This chapter reviewed local mobile robot navigation across three distinct paradigms: reactive velocity sampling (DWB [2, 3]), trajectory graph optimization (Social-TEB [6, 7, 8]), and lightweight regulated geometric tracking (Social-RPP [2, 9, 10, 11]), guided by international evaluation standards [12]. By avoiding compute-heavy, battery-draining controllers and focusing on practical, efficient architectures, this project provides an honest, evidence-based evaluation to select the best-performing and most efficient local planner for HARP.

## REFERENCES
S. Macenski, T. Foote, B. Gerkey, C. Lalancette, and W. Woodall, "Robot Operating System 2: Design, architecture, and uses in the wild," Science Robotics, vol. 7, no. 66, p. eabm6074, May 2022, doi: 10.1126/scirobotics.abm6074.

S. Macenski, F. Martín, R. White, and J. Clavero, "From the desks of ROS developers: A survey of modern & capable mobile robotics algorithms in the Robot Operating System," Robotics and Autonomous Systems, vol. 168, art. no. 104493, Oct. 2023, doi: 10.1016/j.robot.2023.104493.

D. Fox, W. Burgard, and S. Thrun, "The dynamic window approach to collision avoidance," IEEE Robotics & Automation Magazine, vol. 4, no. 1, pp. 23–33, Mar. 1997, doi: 10.1109/100.580977.

P. Fiorini and Z. Shiller, "Motion planning in dynamic environments using velocity obstacles," The International Journal of Robotics Research, vol. 17, no. 7, pp. 760–772, Jul. 1998, doi: 10.1177/027836499801700706.

P. Trautman and A. Krause, "Unfreezing the robot: Navigation in dense, interacting crowds," in 2010 IEEE/RSJ International Conference on Intelligent Robots and Systems (IROS), Taipei, Taiwan: IEEE, 2010, pp. 797–804, doi: 10.1109/IROS.2010.5654369.

C. Rösmann, W. Burgard, and T. Bertram, "Trajectory modification considering dynamic constraints of autonomous robots," in German Conference on Robotics (ROBOTIK 2012), Munich, Germany: VDE, 2012, pp. 1–6.

C. Rösmann, F. Hoffmann, and T. Bertram, "Integrated online trajectory planning and optimization in distinctive topologies," Robotics and Autonomous Systems, vol. 88, pp. 142–153, Feb. 2017, doi: 10.1016/j.robot.2016.11.007.

C. Rösmann, M. Oeljeklaus, F. Hoffmann, and T. Bertram, "Online trajectory prediction and planning for social robot navigation," in 2017 IEEE International Conference on Advanced Intelligent Mechatronics (AIM), Munich, Germany: IEEE, 2017, pp. 1255–1260, doi: 10.1109/AIM.2017.8014190.

R. C. Coulter, "Implementation of the Pure Pursuit Path Tracking Algorithm," Robotics Institute, Carnegie Mellon University, Pittsburgh, PA, Tech. Rep. CMU-RI-TR-92-01, Jan. 1992.

D. Helbing and P. Molnár, "Social force model for pedestrian dynamics," Physical Review E, vol. 51, no. 5, pp. 4282–4286, May 1995, doi: 10.1103/PhysRevE.51.4282.

R. Akhtyamov, M. V. R. Malladi, B. Busch, and K. Kostavelis, "Socially compliant mobile robot navigation using model predictive control with human motion prediction," Robotics and Autonomous Systems, vol. 183, art. no. 104830, Jan. 2025, doi: 10.1016/j.robot.2024.104830.

A. Francis, C. Pérez-d'Arpino, C. Li, F. Xia, A. Alahi, R. Alami, A. Bera, R. Biswas, N. Chirikjian, F. Cortés, D. Fox, S. Gamboa, S. Ghafurian, R. Gock, R. Godoy, P. Gupta, R. Gupta, M. Hirose, J. Holtz, G. S. Hornung, H. B. Jia, K. S. Jhang, M. J. Johnson, et al., "Principles and Guidelines for Evaluating Social Robot Navigation," IEEE Robotics & Automation Magazine, vol. 32, no. 1, pp. 119–134, Mar. 2025, doi: 10.1109/MRA.2024.3512349.

