# SUMMARY OF LITERATURE REVIEW AUDIT AND RESEARCH PLAN
**Project:** Humanoid Assistive Robotic Platform (HARP) — Final Year Project (FYP)  
**Topic:** Local Navigation for Differential-Drive Mobile Robots in Pedestrian Corridors  
**Primary Computing Architecture:** Onboard Laptop Host Compute & Differential-Drive Base (Optional Embedded Edge Portability)  
**Audit Scope:** Exactly 12 Essential, Fully Verified Academic References  
**Writing Style:** Clear, Direct, and Accessible Plain English (Zero Complex Jargon)

---

## 1. Quick Overview
This literature review examines how a mobile service robot can navigate shared indoor hallways safely, smoothly, and politely around walking people without overburdening the onboard processor. The robot's primary computing engine is an onboard laptop that concurrently manages LiDAR SLAM, camera-based person tracking, speech recognition, conversational AI, and motor control. Rather than using compute-heavy artificial intelligence or complex sampling controllers (like MPPI with thousands of rollouts, which consume high wattage and cause thermal throttling), our research evaluates the three most practical, low-latency navigation paradigms in robotics:
1. **Global Path Planner (Frozen Reference):** Nav2 Grid A* / NavFn Planner generating the shortest static route on the global map [2].
2. **Pipeline A (Velocity Sampling Baseline):** Standard ROS 2 DWB controller evaluating immediate steering arcs (2–5 ms CPU) [2, 3].
3. **Pipeline B (Trajectory Graph Optimization):** Social-TEB deforming elastic path bands and exploring distinct left vs. right passing routes (8–15 ms CPU) [6, 7, 8].
4. **Pipeline C (Lightweight Regulated Tracking):** Social-RPP (Regulated Pure Pursuit with Social Velocity Scaling) providing curvature and proximity speed regulation (<1 ms CPU, <2% host CPU usage) [2, 9, 10, 11].

### Audit Metrics at a Glance:
- **Total Citations:** Exactly 12 verified papers (meets the strict maximum 12 limit).
- **Verification Status:** 12/12 (100% verified directly from publisher databases).
- **Unresolved Citations:** 0.
- **Direct Project Roles:** Platform [1, 2], DWB Baseline [3, 4, 5], Social-TEB Optimization [6, 7, 8], Pure Pursuit & Social-RPP [2, 9, 10], Hallway Physical Trials [11], and Standard Evaluation Guidelines [12].

---

## 2. Research Problem and Three Candidate Pipelines
When mobile robots drive down busy indoor hallways, they encounter three core challenges:
1. **The Freezing Robot Problem:** Basic reactive planners often get stuck in crowded corridors because they think every direction is blocked [5].
2. **Deciding How to Pass (Left vs. Right):** When approaching a walking person head-on, the robot must decide early whether to pass on the left or right without oscillating back and forth [7, 8].
3. **Shared Compute Budget & System Efficiency:** Because the laptop must power vision, voice AI, and mapping simultaneously, the navigation controller must run in under 20 ms with minimal CPU/GPU overhead, ensuring long battery life and seamless portability to embedded edge hardware if needed.

### The Three Candidate Pipelines Tested:
- **Pipeline A (Tuned DWB Baseline):** Standard ROS 2 velocity sampling planner on 2D maps. Fast and simple, tested to find its exact failure boundaries [2, 3].
- **Pipeline B (Social-TEB Local Planner):** Timed Elastic Band trajectory optimization that deforms paths around dynamic obstacles and explores alternative topological routes (passing left vs. right) in real time [6, 7, 8].
- **Pipeline C (Social-RPP Controller):** Regulated Pure Pursuit with dynamic social slowdown zones, providing ultra-smooth centerline tracking and gentle yielding near pedestrians with under 1 ms calculation time [2, 9, 10, 11].
- **Selection Rule:** We select the simplest, most computationally efficient planner that solves hallway encounters smoothly without freezing or invading personal space.

---

## 3. The 12 Verified Citations
| Ref No. | First Author & Year | What the Paper Is About | Role in HARP | Status |
| :---: | :--- | :--- | :--- | :---: |
| [1] | S. Macenski (2022) | Providing a stable, standardized operating framework for physical mobile robots | Core ROS 2 middleware architecture, node lifecycle, and deterministic execution | Verified |
| [2] | S. Macenski (2023) | Standardizing autonomous mobile robot navigation algorithms in ROS 2 | Nav2 navigation framework, NavFn global planner, DWB, TEB, and RPP controller implementations | Verified |
| [3] | D. Fox (1997) | Real-time obstacle avoidance directly in the robot's velocity control space | Foundational velocity | Verified |
| [4] | P. Fiorini and Z. Shiller (1998) | Avoiding moving obstacles with known constant velocities in real time | Mathematical collision cone geometry for moving obstacles | Verified |
| [5] | P. Trautman and A. Krause (2010) | The Freezing Robot Problem where reactive robots halt because overlapping safety zones make paths appear blocked | Theoretical formulation and proof of the Freezing Robot Problem | Verified |
| [6] | C. Rösmann (2012) | Deforming global navigation paths in real time while respecting robot acceleration and turning limits | Foundational formulation of the Timed Elastic Band local planner (Pipeline B) | Verified |
| [7] | C. Rösmann (2017) | Robots getting trapped in local minima or hesitating when deciding whether to pass on the left or right | TEB multi | Verified |
| [8] | C. Rösmann (2017) | Smoothly overtaking and passing moving pedestrians without sudden jerky direction changes | Extending TEB with moving pedestrian models for social navigation (Social | Verified |
| [9] | R. C. Coulter (1992) | Accurately tracking a predefined path using simple geometric equations without expensive optimization | Foundational geometric pure pursuit path tracking algorithm (Pipeline C) | Verified |
| [10] | D. Helbing and P. Molnár (1995) | Quantifying how humans maintain personal comfort distances when walking past one another | Mathematical formulation of human personal space and repulsive comfort fields | Verified |
| [11] | R. Akhtyamov (2025) | Guiding a mobile robot safely and politely through narrow indoor hallways with walking people | Real | Verified |
| [12] | A. Francis (2025) | Robotics papers using incomparable tests, secret metrics, and unrealistic simulations | International consensus guidelines for fair, standardized social robot testing | Verified |

---

## 4. Deliverable Files
- **`literature_revieww_Harp_Navigation.docx`**: Polished Word document with plain English prose, 4 authentic paper figures (Figures 2.1–2.4), 3 comparison tables, and 12 references.
- **`literature_revieww_Harp_Navigation.pdf`**: Compiled PDF (8 pages) ready for review or printing.
- **`literature_revieww_Harp_Navigation.md`**: Complete markdown chapter text.
- **`literature_revieww_Harp_Navigation_REFERENCE_AUDIT.xlsx` & `.csv`**: 15-column reference audit spreadsheet.
- **`literature_revieww_Harp_Navigation_PAPER_MATRIX.xlsx` & `.csv`**: 12-column synthesis table.
- **`literature_revieww_Harp_Navigation_AUDIT_SUMMARY.md`**: This summary document.

---

```text
Final literature review complete.
Verified references: 12/12.
Citation-to-claim audit: complete.
Unresolved bibliographic entries: 0.
```