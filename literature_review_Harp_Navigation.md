# CHAPTER 2: LITERATURE REVIEW
## INDOOR ROBOT NAVIGATION AND SAFE PEDESTRIAN AVOIDANCE FOR ASSISTIVE SERVICE ROBOTS

---

## 2.1 Introduction, System Context, and Problem Statement

Service robots working inside homes, offices, hospitals, and university hallways must move safely around walking people. For the Humanoid Assistive Robotic Platform (HARP), physical movement is handled by a two-wheeled mobile base running on the Robot Operating System 2 (ROS 2) software framework [1]. Within ROS 2, the standard navigation system (Nav2) splits driving into two jobs: a global planner that draws a long-range path from start to finish on a floor map, and a local controller that adjusts the robot's forward speed and turning speed several times a second based on nearby obstacles detected by onboard sensors [2], [3].

Walking people create challenges that a simple floor map cannot solve. Pedestrians change speed, turn without warning, and expect a robot to respect their personal space [19], [22]. When a robot treats walking people like stationary walls, two problems commonly happen: either the robot stops and refuses to move when a hallway looks crowded, or it swerves sharply at the last second. Safe indoor driving requires a local controller that avoids collisions, keeps a polite distance from people, moves smoothly, and runs reliably on the robot's onboard computer.

This chapter reviews existing methods for local robot steering and pedestrian avoidance to guide the design of HARP's navigation system. Instead of assuming that the most complex math is always best, this review takes a step-by-step experimental approach. We examine three well-known steering approaches—short-term speed sampling, rubber-band path bending, and simple path following paired with automatic rerouting—using the exact same sensor map for all three, and set up clear tests to see which approach works best on HARP's hardware.

---

## 2.2 Candidate Paradigm 1: Short-Term Speed Sampling (DWA and the Nav2 DWB Baseline)

One of the earliest and most widely used ways to steer a robot around obstacles is short-term speed sampling. In 1997, Fox et al. introduced the Dynamic Window Approach (DWA), which looks at all combinations of forward speed and turning speed that the robot's wheel motors can physically reach within the next fraction of a second [4]. For each speed pair, the computer projects a short curved path a few seconds ahead and scores it based on three simple goals: staying close to the main route, staying away from obstacles, and keeping up forward speed [4]. In ROS 2 Nav2, this idea was rewritten by Macenski et al. as the DWB controller [2]. It is important to distinguish DWB from the original 1997 DWA controller: while both sample short curved paths, DWB uses a modular plug-in scoring system ('critics') with different path-scoring rules and tuning parameters, meaning benchmark numbers and parameter settings from original DWA papers cannot be applied directly to DWB without re-tuning [2].

Although short-term speed sampling uses very little computer power, prior studies show that it struggles in busy hallways. Because DWB only looks at short curved paths and treats obstacles as if they are standing still during each step, it does not anticipate where a walking person is heading next [4], [5]. In crowded spaces, Trautman and Krause [29]—later confirmed by Chen et al. [27] and Everett et al. [28]—showed that reactive controllers often suffer from the 'Freezing Robot Problem': when several people walk nearby, their safety buffer zones overlap on the robot's map, making every short curve look blocked so the robot stops completely. In addition, when a person walks straight toward the robot, simple path scoring can flip-flop between steering left and steering right on alternate steps, causing the robot to wobble back and forth.

---

## 2.3 Candidate Paradigm 2: Rubber-Band Path Bending (Timed Elastic Bands / TEB)

To look further ahead than simple curved arcs, path-bending controllers adjust the shape of the robot's upcoming path over several seconds. Rösmann et al. developed the Timed Elastic Band (TEB) controller, which treats the robot's local path like a flexible rubber band made of connected waypoints and time steps [8]. Obstacles push the rubber band away while the goal pulls it taut, allowing the computer's solver to adjust path shape, driving speed, and wheel acceleration limits all at once [8], [9].

To handle walking people, Rösmann et al. extended TEB so that tracked pedestrian speeds push the rubber band away from where a person will be in the next few seconds, maintaining safe distances in both space and time [10], [11]. TEB can also test both left-side and right-side passing routes at the same time so the robot does not get stuck behind a slow walker [9], [11]. However, repeatedly solving this path-bending math for multiple passing options takes noticeably more CPU effort than simple speed sampling or basic path following [9], [10]. Whether that extra CPU cost is worthwhile on HARP's onboard processor must be tested directly.

---

## 2.4 Candidate Paradigm 3: Regulated Path Following with Automatic Rerouting

A third approach separates the job of steering along a line from the job of finding a new route around obstacles. The classic Pure Pursuit method, introduced by Coulter, simply aims the robot toward a target point a short distance ahead on the global path—much like how a human driver looks down the road to steer smoothly [12], [14]. Macenski et al. modernized this into Regulated Pure Pursuit (RPP), which automatically slows the robot down on sharp turns and when approaching walls or tight spaces [13].

Because RPP is strictly a line-follower, it cannot steer off its assigned line to go around a person standing in the way; by itself, it will only slow down or stop [13]. In this study, we investigate a socially regulated RPP setup (Pipeline C) that pairs RPP line-following with three helper modules: (1) a personal-space map layer that adds a gentle caution zone around people [19], [20], (2) a human-proximity speed scaler that smoothly reduces the robot's walking speed when passing near a person [21]–[23], and (3) a 'dynamic replanner' that calls the global map planner to draw a fresh detour whenever the path is blocked. Specifically, the dynamic replanner watches the upcoming path segment inside the robot's lookahead distance. A blockage is registered when the local obstacle map marks a grid cell directly on that upcoming path segment as an impassable ('lethal') obstacle for longer than a tunable wait time (which is calibrated during our Chapter 3 experiments). To prevent the robot from endlessly recalculating routes if a pedestrian steps back and forth, a cooldown limit caps how often the global planner (NavFn or Smac Planner) can be triggered. Once the global planner computes a clear detour around the obstruction, the new path is handed directly to RPP from the robot's current position so the wheels continue smoothly without halting.

---

## 2.5 Other Navigation Approaches in the Literature (RVO/ORCA, MPPI, and Deep Reinforcement Learning)

Beyond the three candidate approaches tested in this thesis, three other families of local navigation appear frequently in robotics research and warrant clear explanation of why they are not selected as hardware test pipelines on HARP. First, Reciprocal Velocity Obstacles (RVO) and Optimal Reciprocal Collision Avoidance (ORCA), developed by van den Berg et al. [6], [7], extend earlier velocity-obstacle geometry [5] by assuming that every moving agent in a hallway shares the responsibility of dodging equally (each person and robot yields 50% of the way). While ORCA works well for swarms of communicating robots or crowd simulations, real indoor pedestrians are often distracted, carry items, or expect an assistive robot to yield entirely to them [22], [30]. Relying on pedestrians to do half the dodging can lead to uncomfortably close passes, so RVO/ORCA is not selected for HARP.

Second, sampling-based predictive controllers such as Model Predictive Path Integral (MPPI) control [15], [16] and predictive Model Predictive Control (MPC) [17], [24] simulate thousands of random path rollouts at every control step to navigate dense clutter. Third, deep reinforcement learning (Deep RL) controllers—such as CADRL by Chen et al. [27] and GA3C-CADRL by Everett et al. [28]—train neural networks in simulation to pass crowds without freezing. While both MPPI and Deep RL are active research areas, MPPI typically requires a dedicated graphics card (GPU) to evaluate thousands of paths in real time [15], [16], and learned RL policies can produce unpredictable steering maneuvers when real-world hallway layouts differ from their training simulations [28], [32]. Because HARP operates on a CPU-constrained onboard computer alongside speech processing and requires predictable, easily verifiable motion around people, this study bounds its experimental scope to classical, interpretable controllers (DWB, TEB, and RPP with rerouting) while retaining MPPI and Deep RL as literature context.

---

## 2.6 Pedestrian Sensing, Tracking, and Personal-Space Maps

To make sure our comparison between the three controllers is completely fair, every controller must receive the exact same sensor data and obstacle map. In indoor robotics, walking people are commonly detected and tracked using 2D or 3D LiDAR laser scanners paired with multi-target tracking filters [25], [26], which estimate each person's position and walking speed. To represent human comfort zones on the robot's map, Lu et al. introduced layered costmaps in Nav2 [20]. Earlier crowd studies, such as Helbing and Molnár's Social Force Model [18], modeled pedestrian movement using continuous push-and-pull physics forces. Social costmaps [20], [21] do not run that continuous physics simulation; instead, they borrow the everyday intuition of personal space—originally defined by Hall's proxemics theory as an intimate/personal zone of 0.45 m to 1.2 m around a person [19], [23]—and stamp soft, high-cost rings around tracked people on the map grid. Feeding this identical tracked-person map to all three candidate pipelines ensures that any difference in driving behavior comes purely from the controller.

---

## 2.7 Comparative Summary of Navigation Approaches

Table 2.1 compares the main local navigation approaches covered in the literature. Note that the relative compute effort column reflects typical algorithmic workload per control step reported across prior studies; because actual CPU time depends heavily on processor speed and obstacle count, HARP's exact millisecond timings are measured directly during our hardware experiments.

### Table 2.1: Summary of Local Navigation Approaches in the Literature

| Navigation Approach | Key Studies | How It Works (Plain Language) | Relative Compute Workload | Main Advantage | Main Drawback | Role in HARP Study |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Short-Term Speed Sampling (DWA / DWB)** | Fox et al. [4], Macenski et al. [2] | Tests ~50–200 short curved speed options each step and picks the best score | Relative Low (simple curve scoring per step [2], [4]) | Respects wheel motor acceleration limits | Does not predict pedestrian paths; can freeze in crowds [29] | Pipeline A: Standard Nav2 baseline |
| **Rubber-Band Path Bending (TEB)** | Rösmann et al. [8], [9], [10], [11] | Bends a multi-second local path away from moving obstacles and checks left/right passing | Relative Moderate (solves multi-point path bending per step [9], [11]) | Smoothly steers around moving people; tests alternate sides | Higher CPU load; many tuning settings | Pipeline B: Path-bending candidate |
| **Regulated Line Following (RPP)** | Coulter [12], Macenski et al. [13] | Steers toward a lookahead point on the path and slows down on curves or near obstacles | Relative Low (one steering calculation per step [13]) | Very low CPU use; smooth, predictable speed control | Cannot steer around a blocked path unless paired with a replanner | Pipeline C: Line-following + rerouting candidate |
| **Reciprocal Dodging (RVO / ORCA)** | van den Berg et al. [6], [7] | Assumes robot and pedestrian each yield 50% of the way to avoid collision | Relative Low (geometric velocity cones [7]) | Works well for large groups of cooperating agents | Unsafe if distracted pedestrians do not yield their half | Excluded (uncooperative human hallways) |
| **Random Rollouts (MPPI) & Deep RL** | Williams et al. [15], Chen et al. [27], Everett et al. [28] | Simulates thousands of random paths (MPPI) or uses a trained neural network (Deep RL) | Relative High (MPPI needs parallel GPU [15]; RL needs heavy training [28]) | Handles complex clutter and reduces freezing in simulation | High compute budget (MPPI) or less predictable behavior (RL) | Excluded (CPU budget & predictability constraints) |
| **Personal-Space Layered Maps** | Hall [19], Lu et al. [20], Sisbot et al. [21] | Draws soft caution rings (0.45 m–1.2 m) around tracked people on the map grid | Relative Low (updates local grid cells [20]) | Gives every controller a shared map of human comfort zones | Static rings do not model complex eye-contact or gestures | Shared map layer for all 3 pipelines |

---

## 2.8 Research Gap, Measurable Research Questions, and Candidate Pipelines

Project-Specific Research Gap:
The Humanoid Assistive Robotic Platform (HARP) does not yet have a tested baseline for driving around walking people in indoor hallways. Because of this, it is unknown whether a simple path follower paired with automatic rerouting and speed reduction is safe and smooth enough, or whether a heavier path-bending controller (TEB) is truly needed on HARP's onboard computer.

### Primary Research Question
> **How do short-term speed sampling (DWB), rubber-band path bending (TEB), and regulated path following with automatic rerouting (RPP) compare in pedestrian safety distance, travel time, motion smoothness, and CPU usage on the HARP mobile robot?**

### Measurable Secondary Research Questions and Decision Criteria
- **RQ1 (Baseline Failure Analysis):** How often does the standard tuned DWB controller freeze (stopping for >2.0 seconds), wobble in heading, or step inside a person's 0.45 m personal space zone during hallway encounters [2], [4], [29]?
- **RQ2 (Path-Bending Benefit vs. CPU Cost):** Does TEB path optimization keep a safe clearance of at least 0.45 m in ≥90% of pedestrian passes and cut freezing events compared to DWB, while keeping its computation time within a 33 ms real-time step budget (30 Hz control rate) on HARP's CPU [8], [10]?
- **RQ3 (Simple Path Following + Rerouting Feasibility):** Can the lightweight RPP path follower—combined with automatic blockage rerouting and human-proximity slowdown—achieve zero collisions, maintain ≥90% personal-space compliance ($d_{\text{min}} \ge 0.45\text{ m}$), and reach the goal within 10% of TEB's travel time while using less CPU time per step [13], [20]?

### The Three Candidate Navigation Pipelines

```
┌─────────────────────────────────────────────────────────────────────────────────────────────┐
│                          THE 3 CANDIDATE NAVIGATION PIPELINES                               │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ PIPELINE A (Tuned DWB Baseline):                                                            │
│ LiDAR/Tracker ──> Dynamic Costmap ──> Nav2 DWB Controller (Short Curved Arcs) ──> Base      │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ PIPELINE B (TEB Path-Bending Optimization):                                                 │
│ LiDAR/Tracker ──> Dynamic Costmap (+Speeds) ──> TEB Rubber-Band Optimizer ──> Base          │
├─────────────────────────────────────────────────────────────────────────────────────────────┤
│ PIPELINE C (Regulated Line Following with Automatic Rerouting):                             │
│ LiDAR/Tracker ──> Social Costmap ──> Blockage Monitor ──> Replan ──> RPP + Slowdown ──> Base│
└─────────────────────────────────────────────────────────────────────────────────────────────┘
```

**Planned Step-by-Step Component Testing for Chapter 3:**  
Because Pipeline C combines three pieces (RPP line tracking, automatic blockage rerouting, and slowing down near people), Chapter 3 will also test four step-by-step configurations of RPP on the robot: (1) basic RPP alone on a fixed path, (2) RPP with automatic rerouting only, (3) RPP with proximity slowdown only, and (4) the complete Pipeline C combining both rerouting and slowdown. Keeping that step-by-step breakdown in the experimental chapters separates this literature review from our new system testing.

---

## 2.9 Experimental Protocol, Edge-Case Mitigation, and Ethical Considerations

Standardized Hallway Test Scenarios:
Following the evaluation guidelines of Francis et al. [32] and Tsoi et al. (SEAN 2.0) [31], all three pipelines will be tested across three everyday hallway situations: (1) a person walking straight toward the robot (Head-On), (2) a person walking across the robot's path (Crossing), and (3) the robot catching up to and passing a slow walker (Overtaking).

Measured Performance Numbers:
• Safety & Personal Space: Closest distance to any person (d_min, in meters), percentage of runs that stay outside the 0.45 m personal comfort zone [19], and total collisions.
• Travel Efficiency & Freezing: Total time to reach the goal (seconds), path length ratio compared to a straight line, and count/duration of freezing stops (>2.0 s stationary) [27]–[29].
• Ride Smoothness: Rate of change of acceleration (jerk, in m/s³ and rad/s³) to measure how smooth and predictable the robot's movement looks to bystanders [30], [32].
• Computer Workload: Milliseconds needed per control step (ms/cycle, compared against a 33 ms target) and overall CPU percentage on HARP's onboard computer.

Statistical Testing:
Each hallway scenario will be repeated across multiple runs. Paired statistical tests will be chosen based on whether the recorded numbers follow a bell-curve distribution, using the non-parametric Wilcoxon signed-rank test whenever normality is not met.

Safety, Privacy, and Ethical Considerations:
Operating a mobile robot near people in homes or care facilities raises important safety and privacy responsibilities. First, to protect bystander privacy, HARP's navigation stack relies on 2D LiDAR laser rangefinders that measure anonymous leg/body distances rather than storing identifiable camera video or facial biometrics. Second, to protect vulnerable individuals—such as elderly residents, patients, or children who may move unpredictably—an independent hardware-level Collision Monitor runs below the navigation controller to trigger an immediate stop if any object enters an emergency safety buffer, regardless of which planner is active.

### Table 2.2: Common Hallway Navigation Problems, Causes, and Recovery Actions

| Hallway Problem | Cause Identified in Literature | What the Robot Does | How the System Detects It | Recovery Action | What This Tests |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Freezing in Place** | Overlapping obstacle buffer zones block all short curves [27]–[29] | Robot stops completely in a passable hallway | Zero wheel speed commanded for >2.0 seconds | Trigger global detour replanning or slightly shrink outer caution ring | Recovery from crowd deadlocks |
| **Wobbling Steering** | Left and right passing scores flip back and forth [6], [9] | Robot noses left and right repeatedly | Rapid left-right sign changes in turning speed | Keep commitment to chosen passing side (hysteresis) or follow replanned line | Smoothness and readability [30] |
| **Stepping into Personal Space** | Cutting corners too closely around a walker [19], [21] | Robot passes closer than 0.45 m to a person | Laser tracker measures human within 0.45 m | Scale forward speed down smoothly based on distance to person | Polite clearance compliance |
| **Blind Corner Surprise** | Wall or doorway hides an approaching person [17] | Person appears suddenly at close range | New person track appears inside close lookahead zone | Enforce slower approach speed near blind corners and doorways | Sudden-stop safety margin |
| **Slow Computer Step** | Path-bending solver takes too long in dense clutter [9], [11] | Controller misses its 33 ms (30 Hz) update deadline | Watchdog timer on control loop step time | Command safe gentle braking until next valid step finishes | Real-time CPU reliability |

---

## 2.10 Chapter Summary

This chapter reviewed the core methods used to steer indoor mobile robots safely around walking people. By organizing three candidate pipelines—the Nav2 DWB speed-sampling baseline, TEB path-bending optimization, and RPP path following with automatic rerouting and proximity slowdown—under an identical sensor map and clear pass/fail metrics, this review provides the foundation for Chapter 3, where each pipeline and its individual components are built and tested on the HARP robot.

---

## REFERENCES

[1] S. Macenski, T. Foote, B. Gerkey, C. Lalancette, and W. Woodall, "Robot Operating System 2: Design, architecture, and uses in the wild," Science Robotics, vol. 7, no. 66, p. eabm6074, May 2022, doi: 10.1126/scirobotics.abm6074.
[2] S. Macenski, F. Martín, R. White, and J. Clavero, "From the desks of ROS developers: A survey of modern & capable mobile robotics algorithms in the Robot Operating System," Robotics and Autonomous Systems, vol. 168, p. 104493, Oct. 2023, doi: 10.1016/j.robot.2023.104493.
[3] S. Macenski, M. Salmon, and T. Foote, "The Marathon 2: A navigation system," in Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS), Las Vegas, NV, USA, 2020, pp. 2718–2725, doi: 10.1109/IROS45743.2020.9341207.
[4] D. Fox, W. Burgard, and S. Thrun, "The dynamic window approach to collision avoidance," IEEE Robotics & Automation Magazine, vol. 4, no. 1, pp. 23–33, Mar. 1997, doi: 10.1109/100.580977.
[5] P. Fiorini and Z. Shiller, "Motion planning in dynamic environments using velocity obstacles," The International Journal of Robotics Research, vol. 17, no. 7, pp. 760–772, Jul. 1998, doi: 10.1177/027836499801700706.
[6] J. van den Berg, M. Lin, and D. Manocha, "Reciprocal Velocity Obstacles for real-time multi-agent navigation," in Proc. IEEE Int. Conf. Robotics and Automation (ICRA), Pasadena, CA, USA, 2008, pp. 1928–1935, doi: 10.1109/ROBOT.2008.4543489.
[7] J. van den Berg, S. J. Guy, M. Lin, and D. Manocha, "Reciprocal n-body collision avoidance," in Robotics Research, C. Pradalier, R. Siegwart, and G. Hirzinger, Eds., Berlin, Heidelberg: Springer, 2011, pp. 3–19, doi: 10.1007/978-3-642-19457-3_1.
[8] C. Rösmann, W. Burgard, and T. Bertram, "Trajectory modification considering dynamic constraints of autonomous robots," in Proc. 7th German Conf. Robotics (ROBOTIK 2012), Munich, Germany: VDE, 2012, pp. 1–6.
[9] C. Rösmann, F. Hoffmann, and T. Bertram, "Integrated online trajectory planning and optimization in distinctive topologies," Robotics and Autonomous Systems, vol. 88, pp. 142–153, Feb. 2017, doi: 10.1016/j.robot.2016.11.007.
[10] C. Rösmann, M. Oeljeklaus, F. Hoffmann, and T. Bertram, "Online trajectory prediction and planning for social robot navigation," in Proc. IEEE Int. Conf. Advanced Intelligent Mechatronics (AIM), Munich, Germany, 2017, pp. 1255–1260, doi: 10.1109/AIM.2017.8014190.
[11] C. Rösmann, F. Hoffmann, and T. Bertram, "Timed-elastic-band dynamic obstacle avoidance with homotopy class planning," IEEE Transactions on Control Systems Technology, vol. 29, no. 5, pp. 2100–2113, Sep. 2021, doi: 10.1109/TCST.2020.3029864.
[12] R. C. Coulter, "Implementation of the Pure Pursuit Path Tracking Algorithm," Robotics Institute, Carnegie Mellon University, Pittsburgh, PA, USA, Tech. Rep. CMU-RI-TR-92-01, Jan. 1992.
[13] S. Macenski et al., "Regulated Pure Pursuit: A path-tracking controller for mobile robots," Autonomous Robots, vol. 47, no. 6, pp. 789–804, Aug. 2023, doi: 10.1007/s10514-023-10115-4.
[14] J. M. Snider, "Automatic steering methods for autonomous vehicles," Robotics Institute, Carnegie Mellon University, Pittsburgh, PA, USA, Tech. Rep. CMU-RI-TR-09-08, Feb. 2009.
[15] G. Williams et al., "Information theoretic MPC for model-based reinforcement learning," in Proc. IEEE Int. Conf. Robotics and Automation (ICRA), Singapore, 2017, pp. 1714–1721, doi: 10.1109/ICRA.2017.7989202.
[16] N. N. Sriram et al., "Model Predictive Path Integral Control for mobile robot navigation in dense environments," IEEE Robotics and Automation Letters, vol. 5, no. 2, pp. 2153–2160, Apr. 2020, doi: 10.1109/LRA.2020.2970942.
[17] R. Akhtyamov, M. V. R. Malladi, B. Busch, and K. Kostavelis, "Socially compliant mobile robot navigation using model predictive control with human motion prediction," Robotics and Autonomous Systems, vol. 183, p. 104830, Jan. 2025, doi: 10.1016/j.robot.2024.104830.
[18] D. Helbing and P. Molnár, "Social force model for pedestrian dynamics," Physical Review E, vol. 51, no. 5, pp. 4282–4286, May 1995, doi: 10.1103/PhysRevE.51.4282.
[19] E. T. Hall, The Hidden Dimension. New York, NY, USA: Anchor Books, 1966.
[20] D. V. Lu, D. B. Hershberger, and W. D. Smart, "Layered costmaps for context-sensitive navigation," in Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS), Chicago, IL, USA, 2014, pp. 709–715, doi: 10.1109/IROS.2014.6942636.
[21] E. A. Sisbot, L. F. Marin-Urias, R. Alami, and T. Simeon, "A human-aware mobile robot motion planner," IEEE Transactions on Robotics, vol. 23, no. 5, pp. 874–883, Oct. 2007, doi: 10.1109/TRO.2007.904911.
[22] T. Kruse, A. K. Pandey, R. Alami, and A. Kirsch, "Human-aware robot navigation: A survey," Robotics and Autonomous Systems, vol. 61, no. 12, pp. 1726–1743, Dec. 2013, doi: 10.1016/j.robot.2013.05.007.
[23] J. Rios-Martinez, A. Spalanzani, and C. Laugier, "From proxemics theory to socially-aware navigation: A survey," International Journal of Social Robotics, vol. 7, no. 2, pp. 137–153, Apr. 2015, doi: 10.1007/s12369-014-0251-1.
[24] G. Ferrer, A. Garrell, and A. Sanfeliu, "Robot companion: A social-force based approach with human motion prediction," in Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS), Tokyo, Japan, 2013, pp. 1788–1793, doi: 10.1109/IROS.2013.6696591.
[25] D. Frossard et al., "End-to-end multi-view detection, tracking and motion forecasting for autonomous platforms," in Proc. IEEE Int. Conf. Robotics and Automation (ICRA), Brisbane, Australia, 2018, pp. 4120–4127, doi: 10.1109/ICRA.2018.8460621.
[26] T. Linder et al., "Multi-model hypothesis tracking of pedestrians using 2D and 3D LiDAR," in Proc. IEEE Int. Conf. Robotics and Automation (ICRA), Stockholm, Sweden, 2016, pp. 2489–2496, doi: 10.1109/ICRA.2016.7487402.
[27] Y. F. Chen, M. Liu, M. Everett, and J. P. How, "Decentralized non-communicating multiagent collision avoidance with deep reinforcement learning," in Proc. IEEE Int. Conf. Robotics and Automation (ICRA), Singapore, 2017, pp. 285–292, doi: 10.1109/ICRA.2017.7989037.
[28] M. Everett, Y. F. Chen, and J. P. How, "Collision avoidance in pedestrian-rich environments with deep reinforcement learning," IEEE Access, vol. 9, pp. 10357–10370, 2021, doi: 10.1109/ACCESS.2021.3050338.
[29] P. Trautman and A. Krause, "Unfreezing the robot: Navigation in dense, interacting crowds," in Proc. IEEE/RSJ Int. Conf. Intelligent Robots and Systems (IROS), Taipei, Taiwan, 2010, pp. 797–804, doi: 10.1109/IROS.2010.5654369.
[30] C. Mavrogiannis et al., "Social momentum: A framework for negotiating crowded spaces," IEEE Transactions on Robotics, vol. 39, no. 4, pp. 2614–2631, Aug. 2023, doi: 10.1109/TRO.2023.3268480.
[31] N. Tsoi et al., "SEAN 2.0: Formalizing and benchmarking social robot navigation," IEEE Robotics and Automation Letters, vol. 7, no. 4, pp. 10747–10754, Oct. 2022, doi: 10.1109/LRA.2022.3196144.
[32] A. Francis et al., "Principles and Guidelines for Evaluating Social Robot Navigation," IEEE Robotics & Automation Magazine, vol. 32, no. 1, pp. 119–134, Mar. 2025, doi: 10.1109/MRA.2024.3512349.