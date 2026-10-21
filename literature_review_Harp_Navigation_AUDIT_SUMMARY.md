# Navigation Literature Review Revision & Audit Summary

**Project:** Humanoid Assistive Robotic Platform (HARP)  
**Topic:** Indoor Robot Navigation and Safe Pedestrian Avoidance  
**Candidate Pipelines:** Pipeline A (Nav2 DWB), Pipeline B (TEB Path Bending), Pipeline C (RPP + Rerouting + Proximity Slowdown)

---

## Summary of Fixes Applied from Academic Critique

1. **Plain, Layman-Friendly Language Throughout:** Replaced dense robotics jargon ("spatio-temporal distance constraints", "homotopy class planning", "non-linear g2o hyper-graph optimization") with clear, everyday explanations ("safety distances in both space and time", "checking both left-side and right-side passing routes", "rubber-band path bending").
2. **Removed Hypothetical Ablation Table from Literature Review (Critique 1.1):** Moved the prospective RPP component ablation table out of the literature review and replaced it with a clear paragraph in Section 2.8 describing the four step-by-step configurations planned for Chapter 3.
3. **Removed Unjustified 1.0 s Threshold (Critique 1.2):** Framed the blockage wait time explicitly as a tunable design setting to be calibrated in Chapter 3 experiments.
4. **Sharpened Dynamic Replanner Specification (Critique 1.3):** Specified what triggers blockage (lethal obstacle cell directly on the lookahead path segment), how replanning oscillation is prevented (cooldown timer capping replan frequency), and how the new global path is handed off smoothly from the robot's current pose.
5. **Replaced Unused Trajectory Prediction Citations with Deep RL / Crowd Freezing Papers (Critique 1.4, 1.9, 1.12):** Replaced unused vehicle/crowd trajectory prediction refs [27], [28] with Chen et al. (CADRL, ICRA 2017) [27] and Everett et al. (GA3C-CADRL, IEEE Access 2021) [28], addressing both the broader Freezing Robot Problem literature and Deep RL social navigation.
6. **Added Explicit RVO/ORCA Justification (Critique 1.5):** Explained how RVO/ORCA works (50/50 shared dodging) and why it is excluded for HARP (distracted indoor pedestrians cannot be assumed to yield 50% of the way).
7. **Distinguished DWA (1997) from Nav2 DWB (2023) (Critique 1.6):** Explained that DWB is a modular plugin-based rewrite with different critics and tuning parameters, so 1997 DWA settings cannot be copied directly.
8. **Clarified Social Force Model vs. Social Costmaps (Critique 1.7):** Clarified that Helbing & Molnár [18] is a continuous physics crowd simulation, whereas layered costmaps [20] borrow its intuition using discrete comfort rings based on Hall's proxemics [19].
9. **Clarified Relative Compute Profiles in Table 2.1 (Critique 1.8):** Grounded compute descriptions in specific per-step algorithmic actions and noted that exact millisecond timings are measured empirically on HARP.
10. **Made Research Questions Falsifiable with Decision Criteria (Critique 1.10):** Added explicit pass/fail benchmarks (≥0.45 m clearance in ≥90% of passes, ≤33 ms control step time at 30 Hz, goal time within 10%).
11. **Justified MPPI and Deep RL Exclusion (Critique 1.11, 1.12):** Explained CPU budget constraints (no dedicated GPU) and predictability requirements for excluding MPPI and Deep RL from hardware trials.
12. **Fixed Table Numbering Order (Critique 1.13):** Tables now appear strictly in order: Table 2.1 followed by Table 2.2.
13. **Added Privacy, Safety, and Ethical Considerations (Critique 3.1):** Added discussion of anonymous 2D LiDAR tracking (no facial recognition video storage), vulnerable pedestrian safety, and independent hardware emergency stop.
14. **Removed Deliverables Metadata Block & Vague Superlatives (Critique 3.2, 3.3, 3.4):** Cleaned header and removed vague intensifiers.
