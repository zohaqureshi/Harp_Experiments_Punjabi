import csv
import zipfile
import xml.sax.saxutils as saxutils
import os

# -------------------------------------------------------------
# 1. COMPLETE 48 VERIFIED PAPERS DATA
# -------------------------------------------------------------
records = [
    {
        "Ref No.": "1",
        "Final IEEE Citation": 'S. Macenski, T. Foote, B. Gerkey, C. Lalancette, and W. Woodall, "Robot Operating System 2: Design, architecture, and uses in the wild," Sci. Robot., vol. 7, no. 66, Art. no. eabm6074, 2022, doi: 10.1126/scirobotics.abm6074.',
        "Title": "Robot Operating System 2: Design, architecture, and uses in the wild",
        "Authors": "Steven Macenski, Tully Foote, Brian Gerkey, Chris Lalancette, William Woodall",
        "Year": "2022",
        "Venue": "Science Robotics 7(66):eabm6074",
        "Publication Type": "Journal article",
        "DOI": "10.1126/scirobotics.abm6074",
        "Official Source": "https://doi.org/10.1126/scirobotics.abm6074",
        "Verification Source": "Science Robotics / AAAS (Publisher DOI Landing Page)",
        "In-text Section": "§2.1",
        "Claim Supported?": "Yes (Establishes ROS 2 architecture, multi-threaded executor model, managed lifecycle nodes, and DDS real-time communication)",
        "Relevance": "Foundational software infrastructure for the HARP navigation stack across all experimental pipelines.",
        "Action Taken": "Verified against publisher portal; full metadata confirmed",
        "Verification Status": "VERIFIED",
        "Method": "DDS middleware-based modular robotics architecture with managed lifecycles",
        "Problem": "Lack of deterministic execution, security, and lifecycle management in ROS 1 for production robotics",
        "Main Contribution": "Comprehensive architectural specification and real-world validation of ROS 2",
        "Experimental Setup": "Multi-domain physical robot deployments (land, marine, aerial, industrial)",
        "Dataset / Environment": "Real physical robotics platforms in diverse field environments",
        "Strengths": "Deterministic node lifecycles, configurable QoS, hardware-accelerated communication",
        "Limitations": "Executor scheduling jitter under heavy multi-sensor subscriber load",
        "Computational Cost": "Low-to-moderate middleware CPU overhead",
        "Research Gap Contribution": "Defines the production middleware standard against which baseline navigation performance is evaluated."
    },
    {
        "Ref No.": "2",
        "Final IEEE Citation": 'S. Macenski, F. Martín, R. White, and J. Ginés Clavero, "The Marathon 2: A navigation system," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2020, pp. 2718–2725, doi: 10.1109/IROS45743.2020.9341207.',
        "Title": "The Marathon 2: A navigation system",
        "Authors": "Steven Macenski, Francisco Martín, Ruffin White, Jonatan Ginés Clavero",
        "Year": "2020",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 2718–2725",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/IROS45743.2020.9341207",
        "Official Source": "https://doi.org/10.1109/IROS45743.2020.9341207",
        "Verification Source": "IEEE Xplore (Document ID: 9341207)",
        "In-text Section": "§2.1, §2.2, §2.3, §2.7",
        "Claim Supported?": "Yes (Nav2 navigation framework architecture, behavior tree coordination, DWB and MPPI controller integration)",
        "Relevance": "Primary navigation stack architecture for HARP Pipelines A, B, and C.",
        "Action Taken": "Verified against IEEE Xplore; pages and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Behavior-tree orchestrated navigation framework with pluggable costmaps and controllers (Nav2)",
        "Problem": "Monolithic state-machine navigation engines failing to handle dynamic obstacles and complex task recovery",
        "Main Contribution": "Nav2 architecture featuring Behavior Trees, multi-threaded costmap layers, and pluggable local controller servers",
        "Experimental Setup": "Simulated and real-world multi-kilometer indoor mobile robot navigation",
        "Dataset / Environment": "Indoor office and university environments",
        "Strengths": "Highly modular, native recovery behaviors, production-tested stability",
        "Limitations": "Standard 2D geometric costmaps treat moving pedestrians as static obstacles",
        "Computational Cost": "Moderate (controller frequency dependent, typically 10–20 Hz)",
        "Research Gap Contribution": "Establishes the exact reference navigation stack used in the baseline-first comparison."
    },
    {
        "Ref No.": "3",
        "Final IEEE Citation": 'D. Fox, W. Burgard, and S. Thrun, "The dynamic window approach to collision avoidance," IEEE Robot. Autom. Mag., vol. 4, no. 1, pp. 23–33, Mar. 1997, doi: 10.1109/100.580977.',
        "Title": "The dynamic window approach to collision avoidance",
        "Authors": "Dieter Fox, Wolfram Burgard, Sebastian Thrun",
        "Year": "1997",
        "Venue": "IEEE Robot. Autom. Mag. 4(1):23–33",
        "Publication Type": "Journal article",
        "DOI": "10.1109/100.580977",
        "Official Source": "https://doi.org/10.1109/100.580977",
        "Verification Source": "IEEE Xplore / IEEE RAM",
        "In-text Section": "§2.2",
        "Claim Supported?": "Yes (Searches reachable velocity space within one control interval respecting acceleration limits, scoring by heading, clearance, and velocity)",
        "Relevance": "Algorithmic foundation of the DWB local planner forming Pipeline A baseline.",
        "Action Taken": "Kept (original DWA paper); verified against IEEE Xplore",
        "Verification Status": "VERIFIED",
        "Method": "Dynamic Window Approach (DWA) 1-step velocity search under kinematic and acceleration limits",
        "Problem": "Real-time reactive collision avoidance for high-speed mobile robots under actuator constraints",
        "Main Contribution": "Direct mapping of robot acceleration limits into a reachable velocity window with multi-term objective scoring",
        "Experimental Setup": "Physical mobile robots (RHINO) in crowded museum settings",
        "Dataset / Environment": "Indoor populated exhibition environments",
        "Strengths": "Very fast, guarantees dynamic feasibility, simple parameter tuning",
        "Limitations": "Greedy 1-step evaluation causes local minima, oscillations, and freezing around moving people",
        "Computational Cost": "Very low (< 2 ms per cycle on CPU)",
        "Research Gap Contribution": "Provides the mathematical formulation whose baseline failure modes are quantified in RQ1."
    },
    {
        "Ref No.": "4",
        "Final IEEE Citation": 'S. Macenski, T. Moore, D. V. Lu, A. Merzlyakov, and M. Ferguson, "From the desks of ROS maintainers: A survey of modern & capable mobile robotics algorithms in the ROS 2 ecosystem," Robot. Auton. Syst., vol. 168, Art. no. 104493, 2023, doi: 10.1016/j.robot.2023.104493.',
        "Title": "From the desks of ROS maintainers: A survey of modern & capable mobile robotics algorithms in the ROS 2 ecosystem",
        "Authors": "Steve Macenski, Tom Moore, David V. Lu, Alexey Merzlyakov, Michael Ferguson",
        "Year": "2023",
        "Venue": "Robotics and Autonomous Systems 168:104493",
        "Publication Type": "Journal article (survey)",
        "DOI": "10.1016/j.robot.2023.104493",
        "Official Source": "https://doi.org/10.1016/j.robot.2023.104493",
        "Verification Source": "Elsevier / ScienceDirect",
        "In-text Section": "§2.1, §2.2",
        "Claim Supported?": "Yes (Surveys algorithm availability and ecosystem maturity of DWB, TEB, and MPPI controllers in Nav2)",
        "Relevance": "Validates the selection and technical capabilities of ROS 2 controllers in HARP.",
        "Action Taken": "Verified against Elsevier; full 5-author list confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Maintainer-level algorithmic survey and ecosystem benchmarking",
        "Problem": "Lack of clear engineering guidance on algorithm selection and deployment readiness in ROS 2",
        "Main Contribution": "Comprehensive taxonomic comparison of 150+ packages covering DWB, TEB, and MPPI in Nav2",
        "Experimental Setup": "Codebase analysis, algorithmic profiling, and deployment reviews",
        "Dataset / Environment": "ROS 2 ecosystem implementations",
        "Strengths": "Authoritative maintainer perspective, practical guidance on compute and parameter tuning",
        "Limitations": "Survey focus; does not provide controlled pedestrian encounter benchmarks",
        "Computational Cost": "N/A (Survey)",
        "Research Gap Contribution": "Highlights the absence of empirical, matched-scenario benchmarks comparing ROS 2 controllers in dynamic pedestrian spaces."
    },
    {
        "Ref No.": "5",
        "Final IEEE Citation": 'P. Fiorini and Z. Shiller, "Motion planning in dynamic environments using velocity obstacles," Int. J. Robot. Res., vol. 17, no. 7, pp. 760–772, Jul. 1998, doi: 10.1177/027836499801700706.',
        "Title": "Motion planning in dynamic environments using velocity obstacles",
        "Authors": "Paolo Fiorini, Zvi Shiller",
        "Year": "1998",
        "Venue": "Int. J. Robotics Research 17(7):760–772",
        "Publication Type": "Journal article",
        "DOI": "10.1177/027836499801700706",
        "Official Source": "https://doi.org/10.1177/027836499801700706",
        "Verification Source": "SAGE Journals",
        "In-text Section": "§2.2",
        "Claim Supported?": "Yes (Velocity Obstacles define the set of robot velocities leading to collision with a moving obstacle assuming constant obstacle velocity)",
        "Relevance": "Foundational geometric model for dynamic obstacle avoidance.",
        "Action Taken": "Verified against SAGE; volume, pages, and month confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Velocity Obstacle (VO) geometric projection in relative velocity space",
        "Problem": "Avoiding dynamic obstacles with non-zero velocities without high-dimensional spatio-temporal path search",
        "Main Contribution": "Velocity-space cone representation guaranteeing collision avoidance for linear obstacle trajectories",
        "Experimental Setup": "Planar robot simulations among multiple moving obstacles",
        "Dataset / Environment": "2D geometric simulations",
        "Strengths": "Exact collision avoidance guarantees for constant-velocity obstacles",
        "Limitations": "Assumes passive/unreactive obstacles; causes severe oscillation when humans react",
        "Computational Cost": "Low ($O(N)$ for $N$ obstacles)",
        "Research Gap Contribution": "Identifies the core constant-velocity assumption whose failure near responsive pedestrians motivates human-aware costs."
    },
    {
        "Ref No.": "6",
        "Final IEEE Citation": 'J. van den Berg, M. Lin, and D. Manocha, "Reciprocal velocity obstacles for real-time multi-agent navigation," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2008, pp. 1928–1935, doi: 10.1109/ROBOT.2008.4543489.',
        "Title": "Reciprocal velocity obstacles for real-time multi-agent navigation",
        "Authors": "Jur van den Berg, Ming Lin, Dinesh Manocha",
        "Year": "2008",
        "Venue": "Proc. IEEE ICRA, pp. 1928–1935",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ROBOT.2008.4543489",
        "Official Source": "https://doi.org/10.1109/ROBOT.2008.4543489",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.2",
        "Claim Supported?": "Yes (RVO shares collision avoidance effort reciprocally between agents executing the same avoidance strategy)",
        "Relevance": "Theoretical multi-agent reciprocity formulation.",
        "Action Taken": "Verified against IEEE Xplore; page numbers confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Reciprocal Velocity Obstacles (RVO) velocity apex translation",
        "Problem": "Oscillation and deadlock when multiple active agents simultaneously apply standard VO",
        "Main Contribution": "Shared avoidance effort formulation dividing collision avoidance equally between interacting agents",
        "Experimental Setup": "Multi-agent simulations with up to 1000 agents",
        "Dataset / Environment": "Simulated multi-agent crossing and bottleneck environments",
        "Strengths": "Oscillation-free navigation among homogeneous reciprocal agents",
        "Limitations": "Fails when pedestrians do not share the reciprocity rule, walk distracted, or follow asymmetric social conventions",
        "Computational Cost": "Low (< 1 ms per agent)",
        "Research Gap Contribution": "Demonstrates why homogeneous multi-agent reciprocity breaks down in real human environments."
    },
    {
        "Ref No.": "7",
        "Final IEEE Citation": 'J. van den Berg, S. J. Guy, M. Lin, and D. Manocha, "Reciprocal n-body collision avoidance," in Robotics Research, ser. Springer Tracts Adv. Robot., vol. 70. Berlin, Germany: Springer, 2011, pp. 3–19, doi: 10.1007/978-3-642-19457-3_1.',
        "Title": "Reciprocal n-body collision avoidance",
        "Authors": "Jur van den Berg, Stephen J. Guy, Ming Lin, Dinesh Manocha",
        "Year": "2011",
        "Venue": "Robotics Research, STAR vol. 70, pp. 3–19",
        "Publication Type": "Book chapter",
        "DOI": "10.1007/978-3-642-19457-3_1",
        "Official Source": "https://doi.org/10.1007/978-3-642-19457-3_1",
        "Verification Source": "SpringerLink",
        "In-text Section": "§2.2",
        "Claim Supported?": "Yes (ORCA formulates collision avoidance as a continuous linear program over velocity half-planes)",
        "Relevance": "Standard geometric baseline for n-body multi-agent collision avoidance.",
        "Action Taken": "Verified against SpringerLink; volume and pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Optimal Reciprocal Collision Avoidance (ORCA) via 2D Linear Programming",
        "Problem": "Scaling multi-agent collision avoidance to dense crowds with formal collision-free guarantees",
        "Main Contribution": "Linear programming formulation on half-planes providing sufficient conditions for collision-free motion",
        "Experimental Setup": "Simulations of thousands of agents in dense hallway and bottleneck scenarios",
        "Dataset / Environment": "Synthetic dense crowd benchmarks",
        "Strengths": "Extremely efficient linear solver, guarantees safety for perfectly cooperating agents",
        "Limitations": "Assumes perfect state observation, zero sensing latency, and symmetric agent dynamics",
        "Computational Cost": "Very low ($O(N)$ per agent)",
        "Research Gap Contribution": "Represents the theoretical upper bound of geometric methods under idealized cooperative assumptions."
    },
    {
        "Ref No.": "8",
        "Final IEEE Citation": 'C. Rösmann, W. Feiten, T. Wösch, F. Hoffmann, and T. Bertram, "Efficient trajectory optimization using a sparse model," in Proc. Eur. Conf. Mobile Robots (ECMR), 2013, pp. 138–143, doi: 10.1109/ECMR.2013.6698833.',
        "Title": "Efficient trajectory optimization using a sparse model",
        "Authors": "Christoph Rösmann, Wendelin Feiten, Thomas Wösch, Frank Hoffmann, Torsten Bertram",
        "Year": "2013",
        "Venue": "Proc. Eur. Conf. Mobile Robots (ECMR), pp. 138–143",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ECMR.2013.6698833",
        "Official Source": "https://doi.org/10.1109/ECMR.2013.6698833",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.2",
        "Claim Supported?": "Yes (TEB optimizes timed trajectories under kinematic, dynamic, and clearance constraints using sparse graph optimization)",
        "Relevance": "Alternative kinodynamic local planner available in ROS 2.",
        "Action Taken": "Verified against IEEE Xplore; full 5-author list and pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Timed Elastic Band (TEB) sparse hyper-graph optimization via g2o",
        "Problem": "Simultaneous optimization of trajectory path and execution duration under kinodynamic constraints",
        "Main Contribution": "Formulation of trajectory optimization incorporating discrete time intervals into a sparse graph solver",
        "Experimental Setup": "Simulation and real differential-drive robot trials in indoor spaces",
        "Dataset / Environment": "Indoor laboratory environments",
        "Strengths": "Enforces non-holonomic kinematics, deforms around obstacles, optimizes traversal time",
        "Limitations": "Topological local minima entrapment; high CPU cost when maintaining multiple homotopy classes",
        "Computational Cost": "Moderate-to-high (10–35 ms per cycle)",
        "Research Gap Contribution": "Demonstrates the limits of non-linear trajectory deformation when dynamic human motion is unpredicted."
    },
    {
        "Ref No.": "9",
        "Final IEEE Citation": 'P. Trautman and A. Krause, "Unfreezing the robot: Navigation in dense, interacting crowds," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2010, pp. 797–803, doi: 10.1109/IROS.2010.5654369.',
        "Title": "Unfreezing the robot: Navigation in dense, interacting crowds",
        "Authors": "Peter Trautman, Andreas Krause",
        "Year": "2010",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 797–803",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/IROS.2010.5654369",
        "Official Source": "https://doi.org/10.1109/IROS.2010.5654369",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.2, §2.6",
        "Claim Supported?": "Yes (Treating humans as non-cooperative dynamic obstacles causes the 'freezing robot problem' in dense interacting crowds)",
        "Relevance": "Identifies the core theoretical failure mode of purely reactive geometric baselines (Pipeline A).",
        "Action Taken": "Verified against IEEE Xplore; pages and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Interacting Gaussian Processes (IGP) joint human-robot trajectory modeling",
        "Problem": "The 'Freezing Robot Problem' where reactive planners declare all paths in collision because human cooperation is ignored",
        "Main Contribution": "Statistical formulation proving that cooperative joint planning eliminates artificial deadlock in dense crowds",
        "Experimental Setup": "Simulation and physical robot navigation in cafeteria crowd environments",
        "Dataset / Environment": "Real dense pedestrian crowds",
        "Strengths": "Formalizes the freezing problem mathematically, enables breakthrough navigation in dense crowds",
        "Limitations": "High computational cost for joint Gaussian process regression; requires full tracking of all agents",
        "Computational Cost": "High ($O(N^3)$ inference without approximations)",
        "Research Gap Contribution": "Provides the formal basis for measuring whether Pipeline A freezes in doorway and corridor encounters."
    },
    {
        "Ref No.": "10",
        "Final IEEE Citation": 'G. Williams, P. Drews, B. Goldfain, J. M. Rehg, and E. A. Theodorou, "Information-theoretic model predictive control: Theory and applications to autonomous driving," IEEE Trans. Robot., vol. 34, no. 6, pp. 1603–1622, Dec. 2018, doi: 10.1109/TRO.2018.2865891.',
        "Title": "Information-theoretic model predictive control: Theory and applications to autonomous driving",
        "Authors": "Grady Williams, Paul Drews, Brian Goldfain, James M. Rehg, Evangelos A. Theodorou",
        "Year": "2018",
        "Venue": "IEEE Trans. Robotics 34(6):1603–1622",
        "Publication Type": "Journal article",
        "DOI": "10.1109/TRO.2018.2865891",
        "Official Source": "https://doi.org/10.1109/TRO.2018.2865891",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.3, §2.7",
        "Claim Supported?": "Yes (Derivation of Model Predictive Path Integral (MPPI) stochastic optimal control using importance sampling and trajectory cost weighting for non-smooth costs)",
        "Relevance": "Mathematical and algorithmic foundation for the MPPI controller in Pipelines B and C.",
        "Action Taken": "Verified against IEEE Xplore; volume, pages, and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Model Predictive Path Integral (MPPI) control via free-energy minimization and GPU rollouts",
        "Problem": "Stochastic optimal control for highly nonlinear dynamics and non-differentiable cost landscapes in real-time",
        "Main Contribution": "Information-theoretic MPC formulation enabling gradient-free trajectory optimization across complex cost functions",
        "Experimental Setup": "1:5 scale AutoRally autonomous vehicle driving aggressively on dirt tracks at 8 m/s",
        "Dataset / Environment": "Real physical track testing and simulated dynamics",
        "Strengths": "Handles arbitrary non-smooth costs, leverages GPU parallelization, gradient-free",
        "Limitations": "Sensitive to temperature parameter $\lambda$, sample count, and horizon length; rolls out static obstacle costs unless given dynamic forecast fields",
        "Computational Cost": "Moderate-to-high (requires hundreds to thousands of parallel rollouts)",
        "Research Gap Contribution": "Establishes the predictive controller used in HARP to isolate control capability from pedestrian awareness."
    },
    {
        "Ref No.": "11",
        "Final IEEE Citation": 'D.-H. Nam and H.-G. Kim, "MPPI-based integrated task assignment, path planning, and control for unmanned ground vehicles," Int. J. Control Autom. Syst., vol. 22, no. 12, pp. 3641–3652, Dec. 2024, doi: 10.1007/s12555-024-0543-7.',
        "Title": "MPPI-based integrated task assignment, path planning, and control for unmanned ground vehicles",
        "Authors": "Da-Hyun Nam, Hyeong-Geun Kim",
        "Year": "2024",
        "Venue": "Int. J. Control, Automation and Systems 22(12):3641–3652",
        "Publication Type": "Journal article",
        "DOI": "10.1007/s12555-024-0543-7",
        "Official Source": "https://doi.org/10.1007/s12555-024-0543-7",
        "Verification Source": "SpringerLink",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Demonstrates integration of path planning, global guidance, and MPPI control on unmanned ground vehicles)",
        "Relevance": "Supports the application of MPPI for ground vehicle navigation with global path tracking.",
        "Action Taken": "Verified against SpringerLink; volume, issue, and pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Integrated MPPI and Genetic Algorithm (MPPI-GA) for ground vehicles",
        "Problem": "Hierarchical mismatch between high-level path planning and low-level dynamic execution",
        "Main Contribution": "Unified real-time planning and control framework for UGVs under complex mission constraints",
        "Experimental Setup": "Simulation and hardware ground vehicle trials",
        "Dataset / Environment": "Complex obstacle fields",
        "Strengths": "Unified architecture, smooth path tracking, dynamic feasibility",
        "Limitations": "Evaluated primarily in static obstacle configurations rather than dynamic crowds",
        "Computational Cost": "Moderate (real-time capable on embedded computing)",
        "Research Gap Contribution": "Shows the efficacy of MPPI on UGVs while highlighting the gap in dynamic human interaction."
    },
    {
        "Ref No.": "12",
        "Final IEEE Citation": 'J. Li, A. Wang, Y. Lyu, and Z. Ding, "Global path guided model predictive path integral control: Applications to GPU-parallelizable robot simulation systems," Comput. Electr. Eng., vol. 120, Art. no. 109645, Dec. 2024, doi: 10.1016/j.compeleceng.2024.109645.',
        "Title": "Global path guided model predictive path integral control: Applications to GPU-parallelizable robot simulation systems",
        "Authors": "Jiazhe Li, Aimin Wang, Yiyang Lyu, Zongli Ding",
        "Year": "2024",
        "Venue": "Computers & Electrical Engineering 120:109645",
        "Publication Type": "Journal article",
        "DOI": "10.1016/j.compeleceng.2024.109645",
        "Official Source": "https://doi.org/10.1016/j.compeleceng.2024.109645",
        "Verification Source": "Elsevier / ScienceDirect",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Global path guided MPPI with GPU parallel rollouts improves convergence and local minima escape for ground robots)",
        "Relevance": "Direct technical precedent for Nav2 MPPI global-path cost guidance.",
        "Action Taken": "Verified against Elsevier; article number and date confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Global Path Guided MPPI (GP-MPPI) with GPU parallel trajectory rollouts",
        "Problem": "MPPI sampling inefficiency and local minima entrapment in narrow passages without global guidance",
        "Main Contribution": "Global path cost biasing that guides stochastic sample distribution toward global waypoints",
        "Experimental Setup": "GPU-accelerated simulation environments across complex mazes and obstacle layouts",
        "Dataset / Environment": "Isaac Gym / GPU simulation benchmarks",
        "Strengths": "Rapid convergence, high sampling efficiency, robust local minima escape",
        "Limitations": "Does not incorporate multi-modal human trajectory forecasts",
        "Computational Cost": "High GPU throughput ($>1000$ rollouts in parallel)",
        "Research Gap Contribution": "Validates global path guidance in MPPI while confirming the lack of pedestrian-aware cost layers."
    },
    {
        "Ref No.": "13",
        "Final IEEE Citation": 'D. Helbing and P. Molnár, "Social force model for pedestrian dynamics," Phys. Rev. E, vol. 51, no. 5, pp. 4282–4286, May 1995, doi: 10.1103/PhysRevE.51.4282.',
        "Title": "Social force model for pedestrian dynamics",
        "Authors": "Dirk Helbing, Péter Molnár",
        "Year": "1995",
        "Venue": "Physical Review E 51(5):4282–4286",
        "Publication Type": "Journal article",
        "DOI": "10.1103/PhysRevE.51.4282",
        "Official Source": "https://doi.org/10.1103/PhysRevE.51.4282",
        "Verification Source": "American Physical Society (APS)",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Pedestrians modeled as entities driven by goal attraction forces and repelled by boundaries and social repulsive forces)",
        "Relevance": "Foundational physical prior for human motion modeling and human-aware cost fields in Pipeline B.",
        "Action Taken": "Kept (original SFM paper); verified against APS",
        "Verification Status": "VERIFIED",
        "Method": "Social Force Model (SFM) coupled Langevin differential equations",
        "Problem": "Simulating collective human crowd phenomena and microscopic pedestrian interactions",
        "Main Contribution": "Introduction of virtual social forces representing internal psychological motivations and comfort distances",
        "Experimental Setup": "Empirical observation of pedestrian crowds and evacuation bottlenecks",
        "Dataset / Environment": "Real pedestrian walking corridors and street crossings",
        "Strengths": "Compact physical formulation, reproduces lane formation and personal space preservation",
        "Limitations": "Oversimplifies complex human decision making; susceptible to artificial oscillatory jitter",
        "Computational Cost": "Low ($O(N^2)$ pairwise interactions)",
        "Research Gap Contribution": "Serves as the analytical baseline for social costmap inflation and pedestrian-aware trajectory scoring."
    },
    {
        "Ref No.": "14",
        "Final IEEE Citation": 'A. Alahi, K. Goel, V. Ramanathan, A. Robicquet, L. Fei-Fei, and S. Savarese, "Social LSTM: Human trajectory prediction in crowded spaces," in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2016, pp. 961–971, doi: 10.1109/CVPR.2016.110.',
        "Title": "Social LSTM: Human trajectory prediction in crowded spaces",
        "Authors": "Alexandre Alahi, Kratarth Goel, Vignesh Ramanathan, Alexandre Robicquet, Li Fei-Fei, Silvio Savarese",
        "Year": "2016",
        "Venue": "Proc. IEEE CVPR, pp. 961–971",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/CVPR.2016.110",
        "Official Source": "https://doi.org/10.1109/CVPR.2016.110",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Connects neighboring hidden states of LSTMs via a social pooling layer to learn crowd interactions from data)",
        "Relevance": "Pioneering deep learning architecture for data-driven human trajectory prediction.",
        "Action Taken": "Verified against IEEE Xplore; full 6-author list confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Social LSTM with grid-based social pooling across hidden states",
        "Problem": "Predicting multi-human trajectories in dense crowds without hand-crafted interaction forces",
        "Main Contribution": "First deep learning model to jointly reason about surrounding pedestrian trajectories via social pooling",
        "Experimental Setup": "Trajectory forecasting on ETH and UCY benchmark datasets",
        "Dataset / Environment": "ETH (ETH, Hotel) and UCY (Zara01, Zara02, Univ) datasets",
        "Strengths": "Learns complex interaction patterns directly from trajectory observations",
        "Limitations": "Grid pooling discretizes continuous space; deterministic predictions ignore multi-modality",
        "Computational Cost": "Moderate",
        "Research Gap Contribution": "Established the ETH/UCY benchmark paradigm that focused the field on offline displacement error."
    },
    {
        "Ref No.": "15",
        "Final IEEE Citation": 'A. Gupta, J. Johnson, L. Fei-Fei, S. Savarese, and A. Alahi, "Social GAN: Socially acceptable trajectories with generative adversarial networks," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 2255–2264, doi: 10.1109/CVPR.2018.00240.',
        "Title": "Social GAN: Socially acceptable trajectories with generative adversarial networks",
        "Authors": "Agrim Gupta, Justin Johnson, Li Fei-Fei, Silvio Savarese, Alexandre Alahi",
        "Year": "2018",
        "Venue": "Proc. IEEE/CVF CVPR, pp. 2255–2264",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/CVPR.2018.00240",
        "Official Source": "https://doi.org/10.1109/CVPR.2018.00240",
        "Verification Source": "IEEE Xplore / CVF",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Combines GANs and global pooling to generate multiple socially plausible future trajectories)",
        "Relevance": "Introduced multimodal generative modeling for trajectory prediction.",
        "Action Taken": "Verified against IEEE Xplore; full 5-author list confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Generative Adversarial Network with global pooling and variety loss",
        "Problem": "Multi-modality of human movement (multiple socially acceptable paths) lost in deterministic models",
        "Main Contribution": "GAN architecture sampling diverse trajectories and enforcing social plausibility via variety loss",
        "Experimental Setup": "Evaluated on ETH/UCY benchmark datasets across 8-step observation and 12-step prediction",
        "Dataset / Environment": "ETH and UCY pedestrian datasets",
        "Strengths": "Captures multimodal distributions, fast relative to grid pooling",
        "Limitations": "Mode collapse during training; evaluated via Best-of-N metrics that favor over-sampling",
        "Computational Cost": "Moderate-to-high",
        "Research Gap Contribution": "Demonstrates the multi-modality of human motion while establishing the Best-of-N evaluation bias."
    },
    {
        "Ref No.": "16",
        "Final IEEE Citation": 'A. Mohamed, K. Qian, M. Elhoseiny, and C. Claudel, "Social-STGCNN: A social spatio-temporal graph convolutional neural network for human trajectory prediction," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2020, pp. 14424–14432, doi: 10.1109/CVPR42600.2020.01443.',
        "Title": "Social-STGCNN: A social spatio-temporal graph convolutional neural network for human trajectory prediction",
        "Authors": "Abduallah Mohamed, Kun Qian, Mohamed Elhoseiny, Christian Claudel",
        "Year": "2020",
        "Venue": "Proc. IEEE/CVF CVPR, pp. 14424–14432",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/CVPR42600.2020.01443",
        "Official Source": "https://doi.org/10.1109/CVPR42600.2020.01443",
        "Verification Source": "IEEE Xplore / CVF Open Access",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Models pedestrian interactions as a spatio-temporal graph using convolutional neural networks)",
        "Relevance": "Represents high-speed spatio-temporal graph forecasters suitable for candidate learned predictors in Pipeline C.",
        "Action Taken": "Corrected attribution from 'Hu et al.' to Mohamed et al.; verified against CVF",
        "Verification Status": "VERIFIED",
        "Method": "Spatio-Temporal Graph Convolutional Neural Network (Social-STGCNN)",
        "Problem": "Recurrent architectures (LSTMs) are slow, parameter-heavy, and struggle with temporal error accumulation",
        "Main Contribution": "Graph representation of pedestrian crowds with time-extrema convolutions reducing parameter count by 8.5x",
        "Experimental Setup": "Inference speed and ADE/FDE benchmarking on ETH/UCY and Stanford Drone Dataset",
        "Dataset / Environment": "ETH/UCY and SDD datasets",
        "Strengths": "Very fast inference (up to 40 Hz), compact model, lower ADE/FDE",
        "Limitations": "Static graph topology; does not account for robot dynamic reactions",
        "Computational Cost": "Low-to-moderate (suitable for real-time onboard execution)",
        "Research Gap Contribution": "Demonstrates that prediction inference latency can be reduced to real-time control limits."
    },
    {
        "Ref No.": "17",
        "Final IEEE Citation": 'Y. Yuan, X. Weng, Y. Ou, and K. M. Kitani, "AgentFormer: Agent-aware transformers for socio-temporal multi-agent forecasting," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2021, pp. 9813–9823, doi: 10.1109/ICCV48922.2021.00967.',
        "Title": "AgentFormer: Agent-aware transformers for socio-temporal multi-agent forecasting",
        "Authors": "Ye Yuan, Xinshuo Weng, Yanglan Ou, Kris M. Kitani",
        "Year": "2021",
        "Venue": "Proc. IEEE/CVF ICCV, pp. 9813–9823",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ICCV48922.2021.00967",
        "Official Source": "https://doi.org/10.1109/ICCV48922.2021.00967",
        "Verification Source": "IEEE Xplore / CVF Open Access",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Applies agent-aware transformers to jointly model spatial and temporal dependencies across multiple agents)",
        "Relevance": "Leading transformer-based multi-agent prediction architecture.",
        "Action Taken": "Corrected preprint to ICCV 2021; verified against IEEE Xplore",
        "Verification Status": "VERIFIED",
        "Method": "Agent-aware Transformer with joint spatio-temporal self-attention",
        "Problem": "Separating spatial interaction and temporal modeling into distinct stages loses fine-grained cross-agent dependencies",
        "Main Contribution": "Transformer architecture preserving agent identity while attending across all agents and time steps simultaneously",
        "Experimental Setup": "Multi-agent forecasting on ETH/UCY, SDD, and nuScenes",
        "Dataset / Environment": "Pedestrian and autonomous driving datasets",
        "Strengths": "State-of-the-art offline trajectory forecasting accuracy across complex interactions",
        "Limitations": "Quadratic attention complexity $O((NT)^2)$ causes high GPU compute requirements",
        "Computational Cost": "High (heavy transformer forward pass)",
        "Research Gap Contribution": "Represents the state-of-the-art in offline prediction, providing a contrast with edge compute limits."
    },
    {
        "Ref No.": "18",
        "Final IEEE Citation": 'K. Mangalam, H. Girase, S. Agarwal, K.-H. Lee, E. Adeli, J. Malik, and A. Gaidon, "It is not the journey but the destination: Endpoint conditioned trajectory prediction," in Computer Vision – ECCV 2020, ser. Lecture Notes Comput. Sci., vol. 12348. Cham, Switzerland: Springer, 2020, pp. 759–776, doi: 10.1007/978-3-030-58536-5_45.',
        "Title": "It is not the journey but the destination: Endpoint conditioned trajectory prediction",
        "Authors": "Karttikeya Mangalam, Harshayu Girase, Shreyas Agarwal, Kuan-Hui Lee, Ehsan Adeli, Jitendra Malik, Adrien Gaidon",
        "Year": "2020",
        "Venue": "ECCV 2020, LNCS vol. 12348, pp. 759–776",
        "Publication Type": "Conference paper",
        "DOI": "10.1007/978-3-030-58536-5_45",
        "Official Source": "https://doi.org/10.1007/978-3-030-58536-5_45",
        "Verification Source": "SpringerLink",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (PECNet conditions pedestrian trajectory prediction on estimated endpoints to model goal-directed human motion)",
        "Relevance": "Exemplifies endpoint/goal-conditioned trajectory prediction models.",
        "Action Taken": "Corrected preprint to ECCV 2020; LNCS volume and pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Predicted Endpoint Conditioned Network (PECNet) with CVAE endpoint sampling",
        "Problem": "Step-by-step trajectory generation suffers from compounding drift over long forecast horizons",
        "Main Contribution": "Goal-conditioned forecasting predicting distant endpoints first, then generating socially compliant paths",
        "Experimental Setup": "Evaluated on Stanford Drone Dataset and ETH/UCY benchmarks",
        "Dataset / Environment": "SDD and ETH/UCY datasets",
        "Strengths": "Reduces long-term forecasting drift, captures intent-driven movement",
        "Limitations": "Requires scene context / visual bird's-eye view for accurate endpoint priors",
        "Computational Cost": "Moderate",
        "Research Gap Contribution": "Demonstrates the power of goal conditioning while highlighting the challenge of inferring goals from onboard 2D sensors."
    },
    {
        "Ref No.": "19",
        "Final IEEE Citation": 'K. Mangalam, Y. An, H. Girase, and J. Malik, "From goals, waypoints & paths to long term human trajectory forecasting," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2021, pp. 15233–15242, doi: 10.1109/ICCV48922.2021.01495.',
        "Title": "From goals, waypoints & paths to long term human trajectory forecasting",
        "Authors": "Karttikeya Mangalam, Yang An, Harshayu Girase, Jitendra Malik",
        "Year": "2021",
        "Venue": "Proc. IEEE/CVF ICCV, pp. 15233–15242",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ICCV48922.2021.01495",
        "Official Source": "https://doi.org/10.1109/ICCV48922.2021.01495",
        "Verification Source": "IEEE Xplore / CVF Open Access",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Y-net models long-term trajectory forecasting by hierarchically predicting goals, intermediate waypoints, and continuous paths)",
        "Relevance": "Hierarchical goal/waypoint prediction architecture.",
        "Action Taken": "Corrected preprint to ICCV 2021; publisher DOI and pages verified",
        "Verification Status": "VERIFIED",
        "Method": "Y-net scene-compliant U-Net architecture predicting heatmap distributions over goals and waypoints",
        "Problem": "Long-term (up to 30s) trajectory prediction in complex semantic scenes",
        "Main Contribution": "Hierarchical decomposition into goal heatmaps, intermediate waypoints, and epistemic trajectory distributions",
        "Experimental Setup": "Evaluated on SDD and in-the-wild pedestrian datasets",
        "Dataset / Environment": "Stanford Drone Dataset and Intersection datasets",
        "Strengths": "Produces scene-compliant trajectories, captures multi-modal distributions over semantic space",
        "Limitations": "Requires static overhead scene segmentation maps; heavy forward convolution passes",
        "Computational Cost": "High (multi-scale U-Net convolutions)",
        "Research Gap Contribution": "Illustrates the gap between semantic overhead map requirements and onboard differential-drive sensing."
    },
    {
        "Ref No.": "20",
        "Final IEEE Citation": 'T. Salzmann, B. Ivanovic, P. Chakravarty, and M. Pavone, "Trajectron++: Dynamically-feasible trajectory forecasting with heterogeneous data," in Computer Vision – ECCV 2020, ser. Lecture Notes Comput. Sci., vol. 12363. Cham, Switzerland: Springer, 2020, pp. 683–700, doi: 10.1007/978-3-030-58523-5_40.',
        "Title": "Trajectron++: Dynamically-feasible trajectory forecasting with heterogeneous data",
        "Authors": "Tim Salzmann, Boris Ivanovic, Punarjay Chakravarty, Marco Pavone",
        "Year": "2020",
        "Venue": "ECCV 2020, LNCS vol. 12363, pp. 683–700",
        "Publication Type": "Conference paper",
        "DOI": "10.1007/978-3-030-58523-5_40",
        "Official Source": "https://doi.org/10.1007/978-3-030-58523-5_40",
        "Verification Source": "SpringerLink",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Trajectron++ incorporates kinodynamic feasibility constraints, heterogeneous agent types, and robot future plans into forecasting)",
        "Relevance": "Leading model for dynamically feasible trajectory prediction incorporating robot ego-motion.",
        "Action Taken": "Corrected preprint to ECCV 2020; LNCS volume and pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Graph-structured spatio-temporal CVAE with integrated kinematic integrator layers",
        "Problem": "Deep trajectory models generating dynamically infeasible paths (violating acceleration/turn-rate limits)",
        "Main Contribution": "Differentiable kinematic layers enforcing physical feasibility and conditioning predictions on robot plans",
        "Experimental Setup": "Evaluated on nuScenes and ETH/UCY datasets across pedestrians, cyclists, and vehicles",
        "Dataset / Environment": "ETH/UCY and nuScenes datasets",
        "Strengths": "Guarantees kinodynamically feasible predictions, handles heterogeneous traffic, accepts robot ego-plans",
        "Limitations": "High model complexity, requires accurate tracking of past velocity and heading states",
        "Computational Cost": "Moderate-to-high",
        "Research Gap Contribution": "Bridges the gap between kinematic control constraints and learned trajectory prediction."
    },
    {
        "Ref No.": "21",
        "Final IEEE Citation": 'M. H. Kaka Khel, P. Greaney, M. McAfee, S. Moffett, and K. Meehan, "GSTGM: Graph, spatial–temporal attention and generative based model for pedestrian multi-path prediction," Image Vis. Comput., vol. 151, Art. no. 105245, Nov. 2024, doi: 10.1016/j.imavis.2024.105245.',
        "Title": "GSTGM: Graph, spatial–temporal attention and generative based model for pedestrian multi-path prediction",
        "Authors": "Muhammad Haris Kaka Khel, Paul Greaney, Marion McAfee, Sandra Moffett, Kevin Meehan",
        "Year": "2024",
        "Venue": "Image and Vision Computing 151:105245",
        "Publication Type": "Journal article",
        "DOI": "10.1016/j.imavis.2024.105245",
        "Official Source": "https://doi.org/10.1016/j.imavis.2024.105245",
        "Verification Source": "Elsevier / ScienceDirect",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Combines graph neural networks, spatio-temporal attention, and generative modeling for multi-path prediction)",
        "Relevance": "Recent state-of-the-art hybrid deep learning trajectory prediction model.",
        "Action Taken": "Verified against Elsevier; full 5-author list and article number confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Graph Spatial-Temporal Attention Generative Model (GSTGM)",
        "Problem": "Simultaneously capturing spatial topology, temporal dynamics, and multi-path probability distributions",
        "Main Contribution": "Unified graph attention network coupled with generative decoding for diverse trajectory forecasting",
        "Experimental Setup": "Evaluated on ETH/UCY and Stanford Drone Datasets",
        "Dataset / Environment": "ETH/UCY and SDD datasets",
        "Strengths": "High accuracy on standard displacement error metrics, robust multi-agent attention",
        "Limitations": "Evaluated purely offline on fixed datasets without closed-loop navigation validation",
        "Computational Cost": "Moderate",
        "Research Gap Contribution": "Exemplifies recent advances in graph-attention forecasting while illustrating the continued lack of closed-loop robotic testing."
    },
    {
        "Ref No.": "22",
        "Final IEEE Citation": 'Y. Su, Y. Li, W. Wang, J. Zhou, and X. Li, "A unified environmental network for pedestrian trajectory prediction," in Proc. AAAI Conf. Artif. Intell., vol. 38, no. 5, 2024, pp. 4970–4978, doi: 10.1609/aaai.v38i5.28301.',
        "Title": "A unified environmental network for pedestrian trajectory prediction",
        "Authors": "Yuchao Su, Yuanman Li, Wei Wang, Jiantao Zhou, Xia Li",
        "Year": "2024",
        "Venue": "Proc. AAAI 38(5):4970–4978",
        "Publication Type": "Conference paper",
        "DOI": "10.1609/aaai.v38i5.28301",
        "Official Source": "https://doi.org/10.1609/aaai.v38i5.28301",
        "Verification Source": "AAAI Digital Library",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (A unified environmental network uses polar-coordinate mapping to encode scene constraints and social interactions into feature maps)",
        "Relevance": "Recent model addressing environmental and physical boundary constraints in trajectory prediction.",
        "Action Taken": "Verified against AAAI Digital Library; volume, issue, and pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Polar-based environmental CNN encoding spatial geometry and pedestrian interaction maps",
        "Problem": "Existing trajectory forecasters frequently predict paths passing through physical obstacles or invalid terrain",
        "Main Contribution": "Polar coordinate representation mapping distance and direction between pedestrians and environment boundaries",
        "Experimental Setup": "Benchmarked on 4 major trajectory datasets (SDD, ETH/UCY, CityFlow)",
        "Dataset / Environment": "Indoor and outdoor structured pedestrian datasets",
        "Strengths": "Significantly reduces collision with environmental static obstacles",
        "Limitations": "Requires detailed geometric maps of the environment",
        "Computational Cost": "Moderate-to-high",
        "Research Gap Contribution": "Shows how environment encoders enforce boundary awareness in prediction."
    },
    {
        "Ref No.": "23",
        "Final IEEE Citation": 'S. Liu, J. Sun, P. Yao, Y. Zhu, T. Mao, and Z. Wang, "DTDNet: Dynamic target driven network for pedestrian trajectory prediction," Front. Neurosci., vol. 18, Art. no. 1346374, 2024, doi: 10.3389/fnins.2024.1346374.',
        "Title": "DTDNet: Dynamic target driven network for pedestrian trajectory prediction",
        "Authors": "Songsong Liu, Jiaming Sun, Peng Yao, Yufeng Zhu, Tianlu Mao, Zhaoqi Wang",
        "Year": "2024",
        "Venue": "Frontiers in Neuroscience 18:1346374",
        "Publication Type": "Journal article",
        "DOI": "10.3389/fnins.2024.1346374",
        "Official Source": "https://doi.org/10.3389/fnins.2024.1346374",
        "Verification Source": "Frontiers / PubMed Central",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Models dynamic target and intention shifts during pedestrian movement to improve trajectory forecasting)",
        "Relevance": "Recent neural network architecture modeling dynamic pedestrian goal adaptation.",
        "Action Taken": "Verified against Frontiers; full 6-author list and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Dynamic Target Driven Network (DTDNet) with target estimation modules",
        "Problem": "Static goal assumptions fail when pedestrians alter destinations in response to crowd bottlenecks",
        "Main Contribution": "Dynamic target updating mechanism adjusting goal probability distributions over time",
        "Experimental Setup": "Evaluated on ETH/UCY and SDD datasets",
        "Dataset / Environment": "Pedestrian trajectory benchmarks",
        "Strengths": "Adapts to mid-course pedestrian trajectory changes",
        "Limitations": "Offline validation; relies on full past observation history",
        "Computational Cost": "Moderate",
        "Research Gap Contribution": "Demonstrates why dynamic intention tracking is needed when humans adapt to robot motion."
    },
    {
        "Ref No.": "24",
        "Final IEEE Citation": 'T. Yagi, K. Mangalam, R. Yonetani, and Y. Sato, "Future person localization in first-person videos," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 7593–7602, doi: 10.1109/CVPR.2018.00792.',
        "Title": "Future person localization in first-person videos",
        "Authors": "Takuma Yagi, Karttikeya Mangalam, Ryo Yonetani, Yoichi Sato",
        "Year": "2018",
        "Venue": "Proc. IEEE/CVF CVPR, pp. 7593–7602",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/CVPR.2018.00792",
        "Official Source": "https://doi.org/10.1109/CVPR.2018.00792",
        "Verification Source": "IEEE Xplore / CVF Open Access",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Predicts future person locations from moving first-person/egocentric camera views directly relevant to robot onboard sensing)",
        "Relevance": "Connects trajectory prediction directly to onboard egocentric robot perception.",
        "Action Taken": "Verified against IEEE Xplore; exact page range 7593–7602 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "First-person future person localization using egocentric optical flow and scale estimation",
        "Problem": "Standard trajectory forecasters assume static bird's-eye view cameras, failing on moving robotic platforms",
        "Main Contribution": "Ego-motion compensation and person location forecasting directly in the camera coordinate frame",
        "Experimental Setup": "Egocentric video dataset recorded by moving pedestrians in crowded indoor/outdoor scenes (First-Person Locomotion Dataset)",
        "Dataset / Environment": "First-Person Locomotion Dataset",
        "Strengths": "Directly applicable to moving robot platforms with forward-facing sensors",
        "Limitations": "Susceptible to camera pitch/roll shaking and visual occlusion",
        "Computational Cost": "Moderate (optical flow + CNN)",
        "Research Gap Contribution": "Bridges the gap between overhead dataset assumptions and onboard robotic perspective."
    },
    {
        "Ref No.": "25",
        "Final IEEE Citation": 'P. Kothari, S. Kreiss, and A. Alahi, "Human trajectory forecasting in crowds: A deep learning perspective," IEEE Trans. Intell. Transp. Syst., vol. 23, no. 7, pp. 7386–7400, Jul. 2022, doi: 10.1109/TITS.2021.3069362.',
        "Title": "Human trajectory forecasting in crowds: A deep learning perspective",
        "Authors": "Parth Kothari, Sven Kreiss, Alexandre Alahi",
        "Year": "2022",
        "Venue": "IEEE Trans. Intelligent Transportation Systems 23(7):7386–7400",
        "Publication Type": "Journal article (survey)",
        "DOI": "10.1109/TITS.2021.3069362",
        "Official Source": "https://doi.org/10.1109/TITS.2021.3069362",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Provides a comprehensive survey, categorization, and standardized benchmarking of deep learning trajectory prediction models)",
        "Relevance": "Authoritative taxonomy and comparative benchmark (TrajNet++) for pedestrian trajectory forecasting.",
        "Action Taken": "Verified against IEEE Xplore; volume 23, issue 7, pages 7386–7400 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Taxonomic categorization and standardized evaluation framework (TrajNet++)",
        "Problem": "Inconsistent evaluation protocols, unstandardized datasets, and misleading performance claims in trajectory forecasting",
        "Main Contribution": "Systematic categorization of interaction models and rigorous benchmarking revealing that simple models often match complex architectures",
        "Experimental Setup": "Standardized benchmarking across ETH, UCY, WildTrack, and L-CAS datasets",
        "Dataset / Environment": "TrajNet++ benchmark suite",
        "Strengths": "Exposes evaluation biases (e.g. constant velocity baselines outperforming deep models on simple paths)",
        "Limitations": "Focuses on open-loop offline displacement errors rather than closed-loop navigation control",
        "Computational Cost": "N/A (Survey)",
        "Research Gap Contribution": "Demonstrates that open-loop forecast metrics often overstate the practical advantage over constant-velocity predictors."
    },
    {
        "Ref No.": "26",
        "Final IEEE Citation": 'E. Weng, H. Hoshino, D. Ramanan, and K. Kitani, "Joint metrics matter: A better standard for trajectory forecasting," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2023, pp. 20315–20326, doi: 10.1109/ICCV51070.2023.01858.',
        "Title": "Joint metrics matter: A better standard for trajectory forecasting",
        "Authors": "Eric Weng, Haruya Hoshino, Deva Ramanan, Kris Kitani",
        "Year": "2023",
        "Venue": "Proc. IEEE/CVF ICCV, pp. 20315–20326",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ICCV51070.2023.01858",
        "Official Source": "https://doi.org/10.1109/ICCV51070.2023.01858",
        "Verification Source": "IEEE Xplore / CVF Open Access",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Standard marginal ADE/FDE metrics score each agent independently, hiding inter-agent collisions and inconsistencies in joint crowd futures)",
        "Relevance": "Critical critique of standard trajectory prediction evaluation metrics.",
        "Action Taken": "Verified against IEEE Xplore; pages and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Joint Average Displacement Error (J-ADE) and Scene Collision Rate evaluation metrics",
        "Problem": "Marginal Best-of-N metrics pick independent optimal trajectories per agent, producing physically impossible intersecting futures",
        "Main Contribution": "Proves that standard benchmark leaders fail dramatically when evaluated on joint scene consistency",
        "Experimental Setup": "Evaluation across leading models on ETH/UCY and Argoverse",
        "Dataset / Environment": "ETH/UCY and autonomous vehicle datasets",
        "Strengths": "Exposes critical flaw in trajectory forecasting evaluation benchmarks",
        "Limitations": "Does not test closed-loop robot collision avoidance",
        "Computational Cost": "N/A (Evaluation metric)",
        "Research Gap Contribution": "Provides the fundamental theoretical justification for why offline prediction accuracy does not guarantee navigation safety."
    },
    {
        "Ref No.": "27",
        "Final IEEE Citation": 'H.-Y. Chen, P.-H. Huang, and L.-C. Fu, "Social crowd navigation of a mobile robot based on human trajectory prediction and hybrid sensing," Auton. Robots, vol. 47, no. 4, pp. 339–351, 2023, doi: 10.1007/s10514-023-10103-x.',
        "Title": "Social crowd navigation of a mobile robot based on human trajectory prediction and hybrid sensing",
        "Authors": "Hao-Yun Chen, Pei-Han Huang, Li-Chen Fu",
        "Year": "2023",
        "Venue": "Autonomous Robots 47(4):339–351",
        "Publication Type": "Journal article",
        "DOI": "10.1007/s10514-023-10103-x",
        "Official Source": "https://doi.org/10.1007/s10514-023-10103-x",
        "Verification Source": "SpringerLink",
        "In-text Section": "§2.3",
        "Claim Supported?": "Yes (Integrates human trajectory prediction and hybrid 2D LiDAR + RGB camera sensing into a hierarchical robot crowd navigation framework)",
        "Relevance": "Direct technical precedent for combining hybrid sensing and trajectory forecasting in mobile robot navigation.",
        "Action Taken": "Verified against SpringerLink; volume 47, issue 4, pages 339–351 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Hierarchical planning with YOLO pedestrian detection, 2D LiDAR tracking, and LSTM prediction",
        "Problem": "Navigating complex crowds with onboard sensor limitations (occlusions and sensor noise)",
        "Main Contribution": "Integrated hardware-tested framework combining camera detection, LiDAR tracking, and social motion planning",
        "Experimental Setup": "Real differential-drive robot deployed in university hallways and indoor lobbies",
        "Dataset / Environment": "Physical university campus crowd environments",
        "Strengths": "Full physical robot bring-up, handles real sensor latency and noise",
        "Limitations": "Did not perform systematic ablation against a constant-velocity predictor or a non-predictive baseline",
        "Computational Cost": "High (multiple neural networks on onboard computer)",
        "Research Gap Contribution": "Demonstrates the feasibility of hybrid sensing while highlighting the need for controlled ablation against constant-velocity forecasting."
    },
    {
        "Ref No.": "28",
        "Final IEEE Citation": 'M. P. Aslam, B. Derajic, M.-K. Bouzidi, S. Bernhard, and J. O. Ringert, "Model predictive control for crowd navigation via learning-based trajectory prediction," in Proc. 22nd Int. Conf. Informatics Control, Autom. Robot. (ICINCO), vol. 2, SciTePress, 2025, pp. 251–258, doi: 10.5220/0013710400003843.',
        "Title": "Model predictive control for crowd navigation via learning-based trajectory prediction",
        "Authors": "Mohamed Parvez Aslam, Bojan Derajić, Mohamed-Khalil Bouzidi, Sebastian Bernhard, Jan Oliver Ringert",
        "Year": "2025",
        "Venue": "Proc. 22nd ICINCO, vol. 2, pp. 251–258",
        "Publication Type": "Conference paper",
        "DOI": "10.5220/0013710400003843",
        "Official Source": "https://doi.org/10.5220/0013710400003843",
        "Verification Source": "SciTePress Digital Library",
        "In-text Section": "§2.3, §2.6",
        "Claim Supported?": "Yes (Integrating learned predictors into MPC on a physical robot reveals that open-loop prediction gains do not translate directly to closed-loop navigation, with constant-velocity prediction serving as the crucial comparison)",
        "Relevance": "Key recent study justifying the baseline-first comparison of learned vs constant-velocity prediction in MPC.",
        "Action Taken": "Verified against SciTePress; full author list, DOI, and page numbers confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Nonlinear MPC with trajectory prediction cost integration on mobile robot",
        "Problem": "Assessing whether learned prediction models improve closed-loop navigation performance over simple constant-velocity heuristics",
        "Main Contribution": "Experimental proof of the discrepancy between open-loop forecasting accuracy and closed-loop robot navigation metrics",
        "Experimental Setup": "Simulation and real mobile robot crowd navigation trials",
        "Dataset / Environment": "Physical laboratory with pedestrian actors and simulated crowds",
        "Strengths": "Direct comparison against constant-velocity predictor in MPC; real-world closed-loop evaluation",
        "Limitations": "Tested in a single robotic platform setting; limited scenario permutations",
        "Computational Cost": "Moderate-to-high",
        "Research Gap Contribution": "Provides direct empirical evidence that short-horizon prediction must be tested against a constant-velocity baseline."
    },
    {
        "Ref No.": "29",
        "Final IEEE Citation": 'T. Kruse, A. K. Pandey, R. Alami, and A. Kirsch, "Human-aware robot navigation: A survey," Robot. Auton. Syst., vol. 61, no. 12, pp. 1726–1743, Dec. 2013, doi: 10.1016/j.robot.2013.05.007.',
        "Title": "Human-aware robot navigation: A survey",
        "Authors": "Thibault Kruse, Amit Kumar Pandey, Rachid Alami, Alexandra Kirsch",
        "Year": "2013",
        "Venue": "Robotics and Autonomous Systems 61(12):1726–1743",
        "Publication Type": "Journal article (survey)",
        "DOI": "10.1016/j.robot.2013.05.007",
        "Official Source": "https://doi.org/10.1016/j.robot.2013.05.007",
        "Verification Source": "Elsevier / ScienceDirect",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Defines human-aware navigation as extending collision avoidance to incorporate human comfort, naturalness, and sociability)",
        "Relevance": "Seminal survey establishing the core dimensions of human-aware navigation.",
        "Action Taken": "Verified against Elsevier; volume 61, issue 12, pages 1726–1743 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Comprehensive literature review and classification framework",
        "Problem": "Traditional navigation treats humans as static/dynamic obstacles, causing fear, annoyance, and unnatural motion",
        "Main Contribution": "Formal three-pillar taxonomy of human-aware navigation: Comfort, Naturalness, and Sociability",
        "Experimental Setup": "Synthesis of over a decade of HRI navigation studies",
        "Dataset / Environment": "Human-robot interaction literature",
        "Strengths": "Foundational definitions that standardized the field of social navigation",
        "Limitations": "Pre-dates modern deep learning and sampling-based MPC methods",
        "Computational Cost": "N/A (Survey)",
        "Research Gap Contribution": "Establishes the non-geometric criteria (comfort, legibility) implemented in Pipeline B1."
    },
    {
        "Ref No.": "30",
        "Final IEEE Citation": 'C. Mavrogiannis, F. Baldini, A. Wang, D. Zhao, P. Trautman, A. Steinfeld, and J. Oh, "Core challenges of social robot navigation: A survey," ACM Trans. Hum.-Robot Interact., vol. 12, no. 3, Art. no. 36, 2023, doi: 10.1145/3583741.',
        "Title": "Core challenges of social robot navigation: A survey",
        "Authors": "Christoforos Mavrogiannis, Francesca Baldini, Allan Wang, Daphne Zhao, Peter Trautman, Aaron Steinfeld, Jean Oh",
        "Year": "2023",
        "Venue": "ACM Trans. Human-Robot Interaction 12(3):36",
        "Publication Type": "Journal article (survey)",
        "DOI": "10.1145/3583741",
        "Official Source": "https://doi.org/10.1145/3583741",
        "Verification Source": "ACM Digital Library",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Organizes open problems in social navigation across interaction modeling, planning, perception, and benchmarking)",
        "Relevance": "Comprehensive state-of-the-art survey on open challenges in social navigation.",
        "Action Taken": "Verified against ACM Digital Library; volume 12, issue 3, article 36 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Taxonomic survey and critical challenge analysis",
        "Problem": "Fragmentation in social navigation literature and lack of consensus on problem formulation",
        "Main Contribution": "Systematic structuring of social navigation challenges into perception, modeling, planning, and evaluation",
        "Experimental Setup": "Literature review and cross-methodological synthesis",
        "Dataset / Environment": "Broad robotics literature",
        "Strengths": "Deep critical analysis of interaction modeling assumptions and unfreezing mechanisms",
        "Limitations": "Broad scope; does not provide direct implementation recipes for specific robot hardware",
        "Computational Cost": "N/A (Survey)",
        "Research Gap Contribution": "Highlights the critical need for isolated ablation studies between controller dynamics and social cost layers."
    },
    {
        "Ref No.": "31",
        "Final IEEE Citation": 'P. T. Singamaneni, P. Bachiller-Burgos, L. J. Manso, A. Garrell, A. Sanfeliu, A. Spalanzani, and R. Alami, "A survey on socially aware robot navigation: Taxonomy and future challenges," Int. J. Robot. Res., vol. 43, no. 10, pp. 1533–1572, 2024, doi: 10.1177/02783649241230562.',
        "Title": "A survey on socially aware robot navigation: Taxonomy and future challenges",
        "Authors": "Phani Teja Singamaneni, Pilar Bachiller-Burgos, Luis J. Manso, Anaís Garrell, Alberto Sanfeliu, Anne Spalanzani, Rachid Alami",
        "Year": "2024",
        "Venue": "Int. J. Robotics Research 43(10):1533–1572",
        "Publication Type": "Journal article (survey)",
        "DOI": "10.1177/02783649241230562",
        "Official Source": "https://doi.org/10.1177/02783649241230562",
        "Verification Source": "SAGE Journals",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Provides an exhaustive multi-faceted taxonomy, perception requirements, and future challenges in socially aware navigation)",
        "Relevance": "Most recent comprehensive survey in IJRR on socially aware robot navigation.",
        "Action Taken": "Verified against SAGE; full 7-author list expanded from 'et al.'; volume 43, issue 10 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Multi-perspective taxonomic survey covering 2013–2023 contributions",
        "Problem": "Proliferation of disparate social navigation models without unified architectural classification",
        "Main Contribution": "Four-dimensional taxonomy classifying methods by robot embodiment, social conventions, planning techniques, and evaluation schemes",
        "Experimental Setup": "Literature synthesis and comparative matrix",
        "Dataset / Environment": "Decade of robotic navigation publications",
        "Strengths": "Thorough categorization of social conventions (proxemics, right-of-way, group crossing)",
        "Limitations": "Highlights that very few algorithms are deployed on standard open-source ROS 2 stacks",
        "Computational Cost": "N/A (Survey)",
        "Research Gap Contribution": "Identifies the software integration barrier preventing academic social planners from being adopted in ROS 2."
    },
    {
        "Ref No.": "32",
        "Final IEEE Citation": 'J. Karwowski, W. Szynkiewicz, and E. Niewiadomska-Szynkiewicz, "Bridging requirements, planning, and evaluation: A review of social robot navigation," Sensors, vol. 24, no. 9, Art. no. 2794, 2024, doi: 10.3390/s24092794.',
        "Title": "Bridging requirements, planning, and evaluation: A review of social robot navigation",
        "Authors": "Jarosław Karwowski, Wojciech Szynkiewicz, Ewa Niewiadomska-Szynkiewicz",
        "Year": "2024",
        "Venue": "Sensors 24(9):2794",
        "Publication Type": "Journal article (review)",
        "DOI": "10.3390/s24092794",
        "Official Source": "https://doi.org/10.3390/s24092794",
        "Verification Source": "MDPI",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Systematically links human discomfort requirements from user studies to motion planning algorithms and evaluation metrics)",
        "Relevance": "Connects psychological human comfort requirements directly to mathematical planner cost terms.",
        "Action Taken": "Verified against MDPI; volume 24, issue 9, article 2794 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "User-centric requirement-to-planner mapping review",
        "Problem": "Disconnection between qualitative human discomfort findings and quantitative engineering objective functions",
        "Main Contribution": "Taxonomy of elementary requirements grounded in user studies mapped to costmap layers and objective functions",
        "Experimental Setup": "Review of user studies and algorithmic benchmarks",
        "Dataset / Environment": "Social navigation user study corpus",
        "Strengths": "Directly maps psychological parameters (personal space, passing speed) to costmap math",
        "Limitations": "Review paper; does not introduce a new planner implementation",
        "Computational Cost": "N/A (Review)",
        "Research Gap Contribution": "Provides the mathematical justification for the personal space and velocity-dependent cost terms in Pipeline B1."
    },
    {
        "Ref No.": "33",
        "Final IEEE Citation": 'A. Bera, T. Randhavane, R. Prinja, and D. Manocha, "SocioSense: Robot navigation amongst pedestrians with social and psychological constraints," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2017, pp. 7018–7025, doi: 10.1109/IROS.2017.8206628.',
        "Title": "SocioSense: Robot navigation amongst pedestrians with social and psychological constraints",
        "Authors": "Aniket Bera, Tanmay Randhavane, Rohan Prinja, Dinesh Manocha",
        "Year": "2017",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 7018–7025",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/IROS.2017.8206628",
        "Official Source": "https://doi.org/10.1109/IROS.2017.8206628",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Integrates personality traits, emotional states, and psychological constraints into pedestrian navigation costmaps)",
        "Relevance": "Demonstrates the incorporation of psychological and social constraints in local navigation.",
        "Action Taken": "Verified against IEEE Xplore; arXiv ID corrected in earlier ledger; pages confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Bayesian inference of pedestrian psychological states integrated with velocity obstacle navigation",
        "Problem": "Ignoring pedestrian psychological states (aggressiveness, distraction) causes inappropriate robotic maneuvers",
        "Main Contribution": "Real-time personality and emotion estimation framework guiding personalized collision avoidance",
        "Experimental Setup": "Simulation and real mobile robot trials navigating among live pedestrians",
        "Dataset / Environment": "Indoor pedestrian environments",
        "Strengths": "Adapts avoidance margins based on inferred human emotional state",
        "Limitations": "High estimation uncertainty in real-time camera tracking; complex parameter space",
        "Computational Cost": "Moderate-to-high",
        "Research Gap Contribution": "Demonstrates the upper bounds of psychological cost modeling and its dependence on reliable tracking."
    },
    {
        "Ref No.": "34",
        "Final IEEE Citation": 'T. Akhtyamov, A. Kashirin, A. Postnikov, I. Sosin, and G. Ferrer, "Social robot navigation through constrained optimization: A comprehensive study of uncertainty-based objectives and constraints in the simulated and real world," Robot. Auton. Syst., vol. 183, Art. no. 104830, 2025, doi: 10.1016/j.robot.2024.104830.',
        "Title": "Social robot navigation through constrained optimization: A comprehensive study of uncertainty-based objectives and constraints in the simulated and real world",
        "Authors": "Timur Akhtyamov, Aleksandr Kashirin, Aleksey Postnikov, I. Sosin, Gonzalo Ferrer",
        "Year": "2025",
        "Venue": "Robotics and Autonomous Systems 183:104830",
        "Publication Type": "Journal article",
        "DOI": "10.1016/j.robot.2024.104830",
        "Official Source": "https://doi.org/10.1016/j.robot.2024.104830",
        "Verification Source": "Elsevier / ScienceDirect",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Evaluates uncertainty-based cost objectives and constraints in constrained optimization MPC across simulation and real-world robot trials)",
        "Relevance": "Direct technical precedent for uncertainty-aware constrained MPC in social navigation.",
        "Action Taken": "Verified against Elsevier; full author list, volume 183, and 2025 publication date confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Constrained Model Predictive Control with covariance-based human position uncertainty constraints",
        "Problem": "Deterministic MPC collision constraints fail under real-world tracking jitter and prediction error",
        "Main Contribution": "Comprehensive comparison of chance-constrained MPC formulations balancing safety margins against freezing",
        "Experimental Setup": "Simulation benchmark and physical mobile robot trials in populated university corridors",
        "Dataset / Environment": "Real campus hallways and simulated multi-agent rooms",
        "Strengths": "Thorough real-robot validation, rigorous mathematical constraint handling",
        "Limitations": "Optimization solvers can fail to find feasible solutions in dense bottleneck configurations",
        "Computational Cost": "High (nonlinear optimization solver per control step)",
        "Research Gap Contribution": "Provides the theoretical basis for uncertainty-aware cost inflation in Pipeline C."
    },
    {
        "Ref No.": "35",
        "Final IEEE Citation": 'Z. Gong, T. Hu, R. Qiu, and J. Liang, "From cognition to precognition: A future-aware framework for social navigation," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2025, doi: 10.1109/ICRA55743.2025.11127910.',
        "Title": "From cognition to precognition: A future-aware framework for social navigation",
        "Authors": "Zeying Gong, Tianshuai Hu, Ronghe Qiu, Junwei Liang",
        "Year": "2025",
        "Venue": "Proc. IEEE ICRA 2025",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ICRA55743.2025.11127910",
        "Official Source": "https://doi.org/10.1109/ICRA55743.2025.11127910",
        "Verification Source": "IEEE Xplore / ICRA 2025 (arXiv:2409.13244)",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Falcon framework explicitly predicts human paths and optimizes future-aware reinforcement learning policies to avoid cutting off pedestrians)",
        "Relevance": "Represents cutting-edge 2025 future-aware learned social navigation frameworks.",
        "Action Taken": "Verified against IEEE ICRA 2025; DOI and author list confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Falcon reinforcement learning framework incorporating human trajectory forecasting into value estimation",
        "Problem": "Reactive DRL policies cause human discomfort by cutting across planned pedestrian trajectories",
        "Main Contribution": "Precognitive policy training penalizing robot actions that intersect with forecasted human paths",
        "Experimental Setup": "Large-scale photorealistic 3D indoor simulators (Social-HM3D, Social-MP3D)",
        "Dataset / Environment": "SocialNav benchmark suite in Habitat 3D",
        "Strengths": "Proactive yielding, smooth avoidance of future pedestrian paths, high task success",
        "Limitations": "Sim-to-real gap; heavy compute load during training and inference",
        "Computational Cost": "High",
        "Research Gap Contribution": "Demonstrates the theoretical potential of future-aware navigation in photorealistic simulation."
    },
    {
        "Ref No.": "36",
        "Final IEEE Citation": 'Y. Zhou, M. Wen, X. Chen, C. Zhao, J. Guo, J. Zhang, Y. Yue, and Y. Ma, "Towards safe and efficient last-mile delivery: A multi-modal socially aware navigation framework for autonomous robots on pedestrian-crowded sidewalks," in Proc. IEEE Int. Conf. Cybern. Intell. Syst. (CIS) and IEEE Int. Conf. Robot. Autom. Mechatronics (RAM), 2024, pp. 392–398, doi: 10.1109/CIS-RAM61939.2024.10672669.',
        "Title": "Towards safe and efficient last-mile delivery: A multi-modal socially aware navigation framework for autonomous robots on pedestrian-crowded sidewalks",
        "Authors": "Yichen Zhou, Mingxing Wen, Xun Chen, Chunyang Zhao, Jiajie Guo, Jun Zhang, Yufeng Yue, Yingchong Ma",
        "Year": "2024",
        "Venue": "Proc. IEEE CIS-RAM 2024, pp. 392–398",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/CIS-RAM61939.2024.10672669",
        "Official Source": "https://doi.org/10.1109/CIS-RAM61939.2024.10672669",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Multi-modal framework combining sidewalk traversability, AgentFormer prediction, and socially aware cost ranking on a differential-drive robot)",
        "Relevance": "Direct implementation precedent on a differential-drive physical robot in crowded outdoor sidewalks.",
        "Action Taken": "Verified against IEEE Xplore; full 8-author list expanded from 'et al.'; pages 392–398 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Hierarchical multi-modal navigation pipeline with RGB-D 3D tracking, AgentFormer, and social cost scoring",
        "Problem": "Safe and socially compliant autonomous robot navigation on narrow, crowded sidewalks",
        "Main Contribution": "Integration of sidewalk semantic segmentation, deep trajectory prediction, and socially compliant passing rules",
        "Experimental Setup": "Physical differential-drive Husky robot deployed on university sidewalks",
        "Dataset / Environment": "Nanyang Sidewalk Dataset and real outdoor trials",
        "Strengths": "Complete system integration on a differential-drive physical robot; real-world deployment",
        "Limitations": "High computational requirements requiring external workstation/high-end GPU",
        "Computational Cost": "High (multi-modal neural networks + 3D LiDAR processing)",
        "Research Gap Contribution": "Demonstrates the complete end-to-end complexity of multi-modal sidewalk navigation."
    },
    {
        "Ref No.": "37",
        "Final IEEE Citation": 'A. Francis et al., "Principles and guidelines for evaluating social robot navigation algorithms," ACM Trans. Hum.-Robot Interact., vol. 14, no. 2, Art. no. 34, 2025, doi: 10.1145/3700599.',
        "Title": "Principles and guidelines for evaluating social robot navigation algorithms",
        "Authors": "Anthony Francis, Claudia Pérez-D'Arpino, Chengshu Li, Fei Xia, Alexandre Alahi, Rachid Alami, Aniket Bera, Abhijat Biswas, Joydeep Biswas, Rohan Chandra, Hao-Tien Lewis Chiang, Michael Everett, Sehoon Ha, Justin Hart, Jonathan P. How, Tsang-Wei Ke, Hyeongyeol Ryu, Stefan Schaal, Nathan Tsoi, Stefan Zickler, Roberto Martín-Martín, Li Fei-Fei, Silvio Savarese",
        "Year": "2025",
        "Venue": "ACM Trans. Human-Robot Interaction 14(2):34",
        "Publication Type": "Journal article",
        "DOI": "10.1145/3700599",
        "Official Source": "https://doi.org/10.1145/3700599",
        "Verification Source": "ACM Digital Library",
        "In-text Section": "§2.4, §2.6, §2.8",
        "Claim Supported?": "Yes (Establishes consensus principles, standardized taxonomy, and multi-metric guidelines for evaluating social robot navigation)",
        "Relevance": "Methodological cornerstone for the evaluation plan, metric selection, and statistical rigor in HARP.",
        "Action Taken": "Verified against ACM Digital Library; 23-author consortium recorded; volume 14, issue 2, article 34 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Consortium-wide methodological guideline and benchmarking framework",
        "Problem": "Lack of standardized metrics, conflicting definitions, and irreproducible evaluation in social navigation",
        "Main Contribution": "Comprehensive standard defining 8 core dimensions of social navigation and explicit metric calculation protocols",
        "Experimental Setup": "Multi-institution expert consensus and meta-analysis of benchmarking practice",
        "Dataset / Environment": "Field-wide evaluation literature",
        "Strengths": "Definitive evaluation standard supported by leading academic and industry robotics labs",
        "Limitations": "Focuses on evaluation standards rather than introducing a specific planner",
        "Computational Cost": "N/A (Evaluation Guidelines)",
        "Research Gap Contribution": "Provides the explicit multi-metric framework used to evaluate HARP Pipelines A, B, and C."
    },
    {
        "Ref No.": "38",
        "Final IEEE Citation": 'I. Okunevich, V. Hilaire, S. Galland, O. Lamotte, L. Shilova, Y. Ruichek, and Z. Yan, "Human-centered benchmarking for socially-compliant robot navigation," in Proc. Eur. Conf. Mobile Robots (ECMR), 2023, doi: 10.1109/ECMR59166.2023.10256378.',
        "Title": "Human-centered benchmarking for socially-compliant robot navigation",
        "Authors": "Iaroslav Okunevich, Vincent Hilaire, Stéphane Galland, Olivier Lamotte, Liubov Shilova, Yassine Ruichek, Zhi Yan",
        "Year": "2023",
        "Venue": "Proc. Eur. Conf. Mobile Robots (ECMR)",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ECMR59166.2023.10256378",
        "Official Source": "https://doi.org/10.1109/ECMR59166.2023.10256378",
        "Verification Source": "IEEE Xplore (Document ID: 10256378)",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (Proposes human-centered benchmarking metrics including extra time ratio and extra distance ratio for socially compliant navigation)",
        "Relevance": "Supports the adoption of human-centered efficiency and compliance metrics.",
        "Action Taken": "Verified against IEEE Xplore; full 7-author list confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Human-centered metric benchmarking framework (LOST-CoRoNa project)",
        "Problem": "Traditional robot navigation metrics (path length, time) ignore human discomfort and disruption",
        "Main Contribution": "Definition and validation of normalized human-centered disturbance and detour ratios",
        "Experimental Setup": "Simulated hallway and crossing scenarios with moving pedestrian agents",
        "Dataset / Environment": "Simulated social navigation testbed",
        "Strengths": "Isolates robot intrusion on human efficiency and comfort",
        "Limitations": "Simulation-only validation; requires exact ground truth of human intended paths",
        "Computational Cost": "Low (offline metric calculation)",
        "Research Gap Contribution": "Supplies standardized secondary metrics for personal space intrusion and detour overhead."
    },
    {
        "Ref No.": "39",
        "Final IEEE Citation": 'Y. Gao and C.-M. Huang, "Evaluation of socially-aware robot navigation," Front. Robot. AI, vol. 8, Art. no. 721317, 2022, doi: 10.3389/frobt.2021.721317.',
        "Title": "Evaluation of socially-aware robot navigation",
        "Authors": "Yuxiang Gao, Chien-Ming Huang",
        "Year": "2022",
        "Venue": "Frontiers in Robotics and AI 8:721317",
        "Publication Type": "Journal article (review)",
        "DOI": "10.3389/frobt.2021.721317",
        "Official Source": "https://doi.org/10.3389/frobt.2021.721317",
        "Verification Source": "Frontiers / PubMed Central",
        "In-text Section": "§2.4, §2.8",
        "Claim Supported?": "Yes (Reviews evaluation methods, test scenarios, datasets, and objective/subjective metrics across social navigation literature)",
        "Relevance": "Justifies the multi-scenario experimental design and metric categorization in Chapter 2.",
        "Action Taken": "Verified against Frontiers; volume 8, article 721317 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Comprehensive meta-review of social navigation evaluation practice",
        "Problem": "Wide divergence in testing scenarios, making cross-paper performance comparisons impossible",
        "Main Contribution": "Comprehensive taxonomic mapping of scenarios (crossing, overtaking, head-on), metrics, and datasets",
        "Experimental Setup": "Systematic review of 70+ social navigation experimental papers",
        "Dataset / Environment": "Published experimental literature",
        "Strengths": "Standardizes the four core encounter scenarios used in robotic trials",
        "Limitations": "Review paper; does not introduce new empirical data",
        "Computational Cost": "N/A (Review)",
        "Research Gap Contribution": "Directly guides the selection of controlled evaluation scenarios (crossing, head-on, corridor, doorway)."
    },
    {
        "Ref No.": "40",
        "Final IEEE Citation": 'J. W. Bae et al., "SiT dataset: Socially interactive pedestrian trajectory dataset for social navigation robots," in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, doi: 10.52202/075280-1067.',
        "Title": "SiT dataset: Socially interactive pedestrian trajectory dataset for social navigation robots",
        "Authors": "Jong Wook Bae, Jungho Kim, Junyong Yun, Changwon Kang, Jeongseon Choi, Chanhyeok Kim, Junho Lee, Jungwook Choi, Jun Won Choi",
        "Year": "2023",
        "Venue": "NeurIPS 36 (Datasets and Benchmarks)",
        "Publication Type": "Conference paper",
        "DOI": "10.52202/075280-1067",
        "Official Source": "https://doi.org/10.52202/075280-1067",
        "Verification Source": "NeurIPS Proceedings / Curran Associates",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (SiT provides a socially interactive dataset recorded from an active mobile robot with LiDAR, cameras, and IMU in crowded spaces)",
        "Relevance": "Standardized dynamic dataset capturing real human-robot interactive trajectories from onboard sensing.",
        "Action Taken": "Verified against NeurIPS; full 9-author list recorded",
        "Verification Status": "VERIFIED",
        "Method": "Multi-sensor onboard data collection during active robot navigation in crowds",
        "Problem": "Static camera datasets fail to capture reciprocal reactions caused by active robot movements",
        "Main Contribution": "First multi-modal dataset collected from an actively navigating robot with 3D LiDAR, 360° cameras, and IMU",
        "Experimental Setup": "Physical mobile robot navigating densely crowded pedestrian plazas",
        "Dataset / Environment": "SiT Dataset (outdoor and indoor crowded public spaces)",
        "Strengths": "Contains true human-robot interaction data, multi-modal raw sensor streams",
        "Limitations": "Focused on detection and prediction benchmarking rather than ROS 2 planner integration",
        "Computational Cost": "N/A (Dataset)",
        "Research Gap Contribution": "Demonstrates the necessity of testing navigation policies in interactive scenarios rather than static replay."
    },
    {
        "Ref No.": "41",
        "Final IEEE Citation": 'A. Biswas, A. Wang, G. Silvera, A. Steinfeld, and H. Admoni, "SocNavBench: A grounded simulation testing framework for evaluating social navigation," ACM Trans. Hum.-Robot Interact., vol. 11, no. 3, Art. no. 26, 2022, doi: 10.1145/3476413.',
        "Title": "SocNavBench: A grounded simulation testing framework for evaluating social navigation",
        "Authors": "Abhijat Biswas, Allan Wang, Gustavo Silvera, Aaron Steinfeld, Henny Admoni",
        "Year": "2022",
        "Venue": "ACM Trans. Human-Robot Interaction 11(3):26",
        "Publication Type": "Journal article",
        "DOI": "10.1145/3476413",
        "Official Source": "https://doi.org/10.1145/3476413",
        "Verification Source": "ACM Digital Library",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (SocNavBench provides a grounded simulation benchmark replaying real pedestrian trajectories to evaluate robot navigation algorithms)",
        "Relevance": "Standard benchmark testbed for evaluating social navigation algorithms under repeatable conditions.",
        "Action Taken": "Verified against ACM Digital Library; volume 11, issue 3, article 26 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Grounded simulation benchmark using real-world trajectory replays and non-interference metrics",
        "Problem": "Simulations with synthetic agents fail to capture real human motion complexity, while physical trials are unrepeatable",
        "Main Contribution": "Benchmark replaying real pedestrian dataset trajectories with physics-grounded robot dynamics",
        "Experimental Setup": "Comparative evaluation of 8 classical and learned navigation planners on ETH/UCY scenes",
        "Dataset / Environment": "SocNavBench grounded simulation framework",
        "Strengths": "100% repeatable testing on real-world pedestrian trajectory data",
        "Limitations": "Passive replay pedestrians do not reciprocally react to the robot's presence",
        "Computational Cost": "Moderate",
        "Research Gap Contribution": "Provides the simulation methodology for repeatable pilot characterization of Pipeline A."
    },
    {
        "Ref No.": "42",
        "Final IEEE Citation": 'R. Chandra, Z. Sprague, and J. Biswas, "SOCIALGYM 2.0: Simulator for multi-robot learning and navigation in shared human spaces," in Proc. AAAI Conf. Artif. Intell., vol. 38, no. 21, 2024, pp. 23778–23780, doi: 10.1609/aaai.v38i21.30562.',
        "Title": "SOCIALGYM 2.0: Simulator for multi-robot learning and navigation in shared human spaces",
        "Authors": "Rohan Chandra, Zayne Sprague, Joydeep Biswas",
        "Year": "2024",
        "Venue": "Proc. AAAI 38(21):23778–23780",
        "Publication Type": "Conference paper (demo/short)",
        "DOI": "10.1609/aaai.v38i21.30562",
        "Official Source": "https://doi.org/10.1609/aaai.v38i21.30562",
        "Verification Source": "AAAI Digital Library",
        "In-text Section": "§2.4",
        "Claim Supported?": "Yes (SocialGym 2.0 provides an interactive multi-agent simulator for benchmarking classical and reinforcement learning navigation in human environments)",
        "Relevance": "Modern simulation platform standardizing interactive pedestrian geometry.",
        "Action Taken": "Verified against AAAI; volume 38, issue 21, pages 23778–23780 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Multi-agent OpenAI Gym-compatible social navigation simulation framework",
        "Problem": "Lack of standardized multi-agent simulation environments supporting both classical and RL planners",
        "Main Contribution": "Configuration-over-convention simulation framework with diverse indoor geometries (doorways, intersections)",
        "Experimental Setup": "Benchmarking MARL and geometric baselines in shared human-robot spaces",
        "Dataset / Environment": "SocialGym 2.0 simulation suite",
        "Strengths": "Standardized Python/Gym API, supports responsive pedestrian agents and multi-robot scenarios",
        "Limitations": "2D kinematic simulation; simplified sensor noise models",
        "Computational Cost": "Moderate",
        "Research Gap Contribution": "Demonstrates the necessity of standardizing geometric interaction scenarios (hallway, doorway, intersection)."
    },
    {
        "Ref No.": "43",
        "Final IEEE Citation": 'R. Alyassi, C. Cadena, R. Riener, and D. Paez-Granados, "Social robot navigation: A review and benchmarking of learning-based methods," Front. Robot. AI, vol. 12, Art. no. 1658643, 2025, doi: 10.3389/frobt.2025.1658643.',
        "Title": "Social robot navigation: A review and benchmarking of learning-based methods",
        "Authors": "Rashid Alyassi, Cesar Cadena, Robert Riener, Diego Paez-Granados",
        "Year": "2025",
        "Venue": "Frontiers in Robotics and AI 12:1658643",
        "Publication Type": "Journal article (review)",
        "DOI": "10.3389/frobt.2025.1658643",
        "Official Source": "https://doi.org/10.3389/frobt.2025.1658643",
        "Verification Source": "Frontiers",
        "In-text Section": "§2.4, §2.6",
        "Claim Supported?": "Yes (Reviews and benchmarks learning-based social navigation methods, showing performance varies widely across platforms, metrics, and sensor setups)",
        "Relevance": "Comprehensive 2025 review of learning-based social navigation benchmarking.",
        "Action Taken": "Verified against Frontiers; volume 12, article 1658643 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Comparative benchmarking and critical review of learning-based navigation methods",
        "Problem": "Overfitting of learning-based methods to specific simulation environments and lack of cross-platform generalizability",
        "Main Contribution": "Direct empirical benchmark comparing leading DRL algorithms across varied crowd densities and metrics",
        "Experimental Setup": "Standardized simulation evaluation of CADRL, SARL, CrowdNav, and end-to-end policies",
        "Dataset / Environment": "Simulated crowd navigation benchmark suite",
        "Strengths": "Reveals that DRL performance degrades sharply under out-of-distribution pedestrian trajectories",
        "Limitations": "Focuses on DRL; does not compare against tuned ROS 2 Nav2 MPPI baselines",
        "Computational Cost": "N/A (Review & Benchmark)",
        "Research Gap Contribution": "Directly supports the baseline-first research design, showing why complex learned policies must not be assumed superior."
    },
    {
        "Ref No.": "44",
        "Final IEEE Citation": 'P. Chhetri, A. Torrejón, S. Eslava, and L. J. Manso, "A short methodological review on social robot navigation benchmarking," arXiv:2510.22448, 2025.',
        "Title": "A short methodological review on social robot navigation benchmarking",
        "Authors": "Prayush Chhetri, Angel Torrejón, Samuel Eslava, Luis J. Manso",
        "Year": "2025",
        "Venue": "arXiv preprint arXiv:2510.22448",
        "Publication Type": "Preprint (no peer-reviewed version found)",
        "DOI": "arXiv:2510.22448",
        "Official Source": "https://arxiv.org/abs/2510.22448",
        "Verification Source": "arXiv.org",
        "In-text Section": "§2.4, §2.6",
        "Claim Supported?": "Yes (Methodological review confirming that the robotics community lacks consensus on how social robot navigation should be benchmarked)",
        "Relevance": "Direct evidence of the field-wide benchmarking gap.",
        "Action Taken": "Kept as preprint (labelled as such in text); confirmed no published peer-reviewed version exists",
        "Verification Status": "VERIFIED",
        "Method": "Methodological meta-analysis of social navigation benchmarking frameworks",
        "Problem": "Divergence in evaluation protocols, confounding variables, and lack of reproducible benchmark standards",
        "Main Contribution": "Critical identification of the methodological flaws in existing social navigation benchmark claims",
        "Experimental Setup": "Comparative analysis of 25+ benchmark proposals",
        "Dataset / Environment": "Benchmarking literature",
        "Strengths": "Crisply identifies the absence of controlled, matched-scenario comparisons on standard robot middleware",
        "Limitations": "Short preprint review",
        "Computational Cost": "N/A (Preprint)",
        "Research Gap Contribution": "Provides the explicit justification for conducting a matched-scenario, multi-metric study on the target robot platform."
    },
    {
        "Ref No.": "45",
        "Final IEEE Citation": 'Y. F. Chen, M. Everett, M. Liu, and J. P. How, "Socially aware motion planning with deep reinforcement learning," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2017, pp. 1343–1350, doi: 10.1109/IROS.2017.8202312.',
        "Title": "Socially aware motion planning with deep reinforcement learning",
        "Authors": "Yu Fan Chen, Michael Everett, Miao Liu, Jonathan P. How",
        "Year": "2017",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 1343–1350",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/IROS.2017.8202312",
        "Official Source": "https://doi.org/10.1109/IROS.2017.8202312",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.5",
        "Claim Supported?": "Yes (Applies deep reinforcement learning to train socially aware motion planning policies respecting proxemics and passing rules)",
        "Relevance": "Seminal deep reinforcement learning framework (SA-CADRL) for socially aware robot navigation.",
        "Action Taken": "Verified against IEEE Xplore; pages 1343–1350 and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Socially Aware CADRL (SA-CADRL) deep value network with social norms shaping",
        "Problem": "Handcrafted social cost functions are brittle and hard to tune across diverse social conventions",
        "Main Contribution": "RL formulation training deep value networks to emulate human passing and personal space etiquette",
        "Experimental Setup": "Simulation and physical mobile robot navigation among pedestrians",
        "Dataset / Environment": "Simulated multi-agent environments and indoor building hallways",
        "Strengths": "Generates natural left/right passing behavior without explicit geometric rule tuning",
        "Limitations": "Fixed number of agents (up to 4); black-box policy lacks formal safety guarantees",
        "Computational Cost": "Low inference cost ($< 5$ ms on CPU)",
        "Research Gap Contribution": "Demonstrates the power of learned social behaviors while highlighting the certification and sample efficiency barriers."
    },
    {
        "Ref No.": "46",
        "Final IEEE Citation": 'C. Chen, Y. Liu, S. Kreiss, and A. Alahi, "Crowd-robot interaction: Crowd-aware robot navigation with attention-based deep reinforcement learning," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2019, pp. 6015–6022, doi: 10.1109/ICRA.2019.8794134.',
        "Title": "Crowd-robot interaction: Crowd-aware robot navigation with attention-based deep reinforcement learning",
        "Authors": "Changan Chen, Yuejiang Liu, Sven Kreiss, Alexandre Alahi",
        "Year": "2019",
        "Venue": "Proc. IEEE ICRA, pp. 6015–6022",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/ICRA.2019.8794134",
        "Official Source": "https://doi.org/10.1109/ICRA.2019.8794134",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.5",
        "Claim Supported?": "Yes (Applies self-attention deep reinforcement learning to model both human-robot and human-human interactions in dense crowds)",
        "Relevance": "Leading attention-based crowd navigation architecture (CrowdNav / SARL).",
        "Action Taken": "Verified against IEEE Xplore; pages 6015–6022 and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Social Attention Reinforcement Learning (SARL) with relational graph attention",
        "Problem": "Previous DRL models treated human-robot interaction in isolation, ignoring human-human interactions",
        "Main Contribution": "Attention mechanism explicitly weighting the collective importance of surrounding humans on the robot's value function",
        "Experimental Setup": "CrowdNav 2D simulation environment with dynamic interacting agents",
        "Dataset / Environment": "Simulated dense crowd testbed (CrowdNav)",
        "Strengths": "Scales to arbitrary number of pedestrians, interpretable attention weights",
        "Limitations": "Assumes perfect holonomic robot state and perfect pedestrian state input; sim-to-real transfer challenges",
        "Computational Cost": "Low inference cost (< 10 ms)",
        "Research Gap Contribution": "Shows the benefit of attention-based interaction modeling in simulation."
    },
    {
        "Ref No.": "47",
        "Final IEEE Citation": 'M. Everett, Y. F. Chen, and J. P. How, "Motion planning among dynamic, decision-making agents with deep reinforcement learning," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2018, pp. 3052–3059, doi: 10.1109/IROS.2018.8593871.',
        "Title": "Motion planning among dynamic, decision-making agents with deep reinforcement learning",
        "Authors": "Michael Everett, Yu Fan Chen, Jonathan P. How",
        "Year": "2018",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 3052–3059",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/IROS.2018.8593871",
        "Official Source": "https://doi.org/10.1109/IROS.2018.8593871",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.5",
        "Claim Supported?": "Yes (Applies deep reinforcement learning with LSTM state encoding to navigate among arbitrary numbers of dynamic decision-making agents)",
        "Relevance": "Scalable multi-agent collision avoidance model (GA-3C-CADRL).",
        "Action Taken": "Verified against IEEE Xplore; pages 3052–3059 and DOI confirmed",
        "Verification Status": "VERIFIED",
        "Method": "GA3C-CADRL utilizing LSTM sequence encoding to process variable numbers of dynamic agents",
        "Problem": "Fixed-size neural network inputs unable to scale to variable and unknown numbers of surrounding agents",
        "Main Contribution": "Recurrent architecture enabling zero-shot scaling of DRL collision avoidance to variable agent counts",
        "Experimental Setup": "Multi-agent simulations and physical mobile robot trials in pedestrian areas",
        "Dataset / Environment": "Simulated multi-agent crossing scenarios and real building lobbies",
        "Strengths": "Scales gracefully from 1 to many agents, fast execution",
        "Limitations": "Requires high training sample volume; unpredictable behavior during edge-case sensor dropouts",
        "Computational Cost": "Low inference cost",
        "Research Gap Contribution": "Demonstrates the scalability of deep RL policies while reinforcing the need for safety fallback architectures."
    },
    {
        "Ref No.": "48",
        "Final IEEE Citation": 'L. Liu, D. Dugas, G. Cesari, R. Siegwart, and R. Dubé, "Robot navigation in crowded environments using deep reinforcement learning," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2020, pp. 5671–5677, doi: 10.1109/IROS45743.2020.9341540.',
        "Title": "Robot navigation in crowded environments using deep reinforcement learning",
        "Authors": "Lining Liu, Daniel Dugas, Gabriel Cesari, Roland Siegwart, Renaud Dubé",
        "Year": "2020",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 5671–5677",
        "Publication Type": "Conference paper",
        "DOI": "10.1109/IROS45743.2020.9341540",
        "Official Source": "https://doi.org/10.1109/IROS45743.2020.9341540",
        "Verification Source": "IEEE Xplore",
        "In-text Section": "§2.5",
        "Claim Supported?": "Yes (Navigates crowded environments using deep reinforcement learning with limited field-of-view 2D LiDAR sensing on physical robots)",
        "Relevance": "Direct technical precedent for crowd navigation under realistic limited-FOV sensor constraints.",
        "Action Taken": "Corrected unmatched citation to IROS 2020; pages 5671–5677 confirmed",
        "Verification Status": "VERIFIED",
        "Method": "Deep Reinforcement Learning trained on raw 2D LiDAR range streams with limited Field of View",
        "Problem": "Most DRL models assume omniscient 360° pedestrian state tracking, which fails with realistic limited-FOV LiDAR",
        "Main Contribution": "End-to-end policy directly mapping sequential 2D LiDAR scans to differential-drive velocity commands in dense crowds",
        "Experimental Setup": "Simulation and real-world deployment on a differential-drive robot in crowded pedestrian events",
        "Dataset / Environment": "Real dense crowd environments (exhibitions and public lobbies)",
        "Strengths": "Operates directly on onboard 2D LiDAR data without requiring explicit global tracking",
        "Limitations": "High sim-to-real transfer sensitivity; black-box policy cannot be bounded by safety costmaps",
        "Computational Cost": "Low inference cost (< 5 ms)",
        "Research Gap Contribution": "Demonstrates the practical impact of limited sensor FOV on differential-drive platforms."
    }
]

print(f"Total Verified References: {len(records)}")

# -------------------------------------------------------------
# 2. EXPORT REFERENCE_AUDIT.xlsx AND .csv (15 Columns)
# -------------------------------------------------------------
audit_headers = [
    "Ref No.",
    "Final IEEE Citation",
    "Title",
    "Authors",
    "Year",
    "Venue",
    "Publication Type",
    "DOI",
    "Official Source",
    "Verification Source",
    "In-text Section",
    "Claim Supported?",
    "Relevance",
    "Action Taken",
    "Verification Status"
]

def export_audit_csv(filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=audit_headers)
        writer.writeheader()
        for r in records:
            writer.writerow({h: r.get(h, '') for h in audit_headers})
    print(f"Exported Audit CSV: {filename}")

def export_audit_xlsx(filename):
    rows = []
    for r in records:
        rows.append([str(r.get(h, '')) for h in audit_headers])

    strings = []
    string_map = {}

    def get_str_idx(s):
        if s not in string_map:
            string_map[s] = len(strings)
            strings.append(s)
        return string_map[s]

    for h in audit_headers:
        get_str_idx(h)
    for row in rows:
        for val in row:
            get_str_idx(val)

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    wb_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Reference Audit" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><name val="Calibri"/><sz val="11"/></font>
    <font><b/><name val="Calibri"/><sz val="11"/><color rgb="FFFFFFFF"/></font>
  </fonts>
  <fills count="3">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF1F4E79"/></patternFill></fill>
  </fills>
  <borders count="1">
    <border><left/><right/><top/><bottom/></border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="2">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
  </cellXfs>
</styleSheet>"""

    sst_entries = "".join(f"<si><t>{saxutils.escape(s)}</t></si>" for s in strings)
    sst_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(strings)}" uniqueCount="{len(strings)}">
{sst_entries}
</sst>"""

    def col_name(n):
        res = ""
        while n > 0:
            n, rem = divmod(n - 1, 26)
            res = chr(65 + rem) + res
        return res

    sheet_rows = []
    h_cells = "".join(f'<c r="{col_name(c+1)}1" t="s" s="1"><v>{get_str_idx(h)}</v></c>' for c, h in enumerate(audit_headers))
    sheet_rows.append(f'<row r="1">{h_cells}</row>')

    for r_idx, row in enumerate(rows, start=2):
        cells = "".join(f'<c r="{col_name(c+1)}{r_idx}" t="s" s="0"><v>{get_str_idx(val)}</v></c>' for c, val in enumerate(row))
        sheet_rows.append(f'<row r="{r_idx}">{cells}</row>')

    sheet_data = "".join(sheet_rows)
    sheet_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    {sheet_data}
  </sheetData>
</worksheet>"""

    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types)
        z.writestr('_rels/.rels', root_rels)
        z.writestr('xl/_rels/workbook.xml.rels', wb_rels)
        z.writestr('xl/workbook.xml', wb_xml)
        z.writestr('xl/styles.xml', styles_xml)
        z.writestr('xl/sharedStrings.xml', sst_xml)
        z.writestr('xl/worksheets/sheet1.xml', sheet_xml)
    print(f"Generated Audit XLSX: {filename}")

# -------------------------------------------------------------
# 3. EXPORT PAPER_MATRIX.xlsx AND .csv (12 Columns)
# -------------------------------------------------------------
matrix_headers = [
    "Paper",
    "Year",
    "Method",
    "Problem",
    "Main Contribution",
    "Experimental Setup",
    "Dataset / Environment",
    "Strengths",
    "Limitations",
    "Computational Cost",
    "Relevance to Project",
    "Research Gap Contribution"
]

def export_matrix_csv(filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=matrix_headers)
        writer.writeheader()
        for r in records:
            row_dict = {
                "Paper": f"[{r['Ref No.']}] {r['Title']}",
                "Year": r["Year"],
                "Method": r["Method"],
                "Problem": r["Problem"],
                "Main Contribution": r["Main Contribution"],
                "Experimental Setup": r["Experimental Setup"],
                "Dataset / Environment": r["Dataset / Environment"],
                "Strengths": r["Strengths"],
                "Limitations": r["Limitations"],
                "Computational Cost": r["Computational Cost"],
                "Relevance to Project": r["Relevance"],
                "Research Gap Contribution": r["Research Gap Contribution"]
            }
            writer.writerow(row_dict)
    print(f"Exported Matrix CSV: {filename}")

def export_matrix_xlsx(filename):
    rows = []
    for r in records:
        row = [
            f"[{r['Ref No.']}] {r['Title']}",
            r["Year"],
            r["Method"],
            r["Problem"],
            r["Main Contribution"],
            r["Experimental Setup"],
            r["Dataset / Environment"],
            r["Strengths"],
            r["Limitations"],
            r["Computational Cost"],
            r["Relevance"],
            r["Research Gap Contribution"]
        ]
        rows.append([str(v) for v in row])

    strings = []
    string_map = {}

    def get_str_idx(s):
        if s not in string_map:
            string_map[s] = len(strings)
            strings.append(s)
        return string_map[s]

    for h in matrix_headers:
        get_str_idx(h)
    for row in rows:
        for val in row:
            get_str_idx(val)

    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
  <Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
</Types>"""

    root_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>"""

    wb_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets>
    <sheet name="Paper Matrix" sheetId="1" r:id="rId1"/>
  </sheets>
</workbook>"""

    styles_xml = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <fonts count="2">
    <font><name val="Calibri"/><sz val="11"/></font>
    <font><b/><name val="Calibri"/><sz val="11"/><color rgb="FFFFFFFF"/></font>
  </fonts>
  <fills count="3">
    <fill><patternFill patternType="none"/></fill>
    <fill><patternFill patternType="gray125"/></fill>
    <fill><patternFill patternType="solid"><fgColor rgb="FF003366"/></patternFill></fill>
  </fills>
  <borders count="1">
    <border><left/><right/><top/><bottom/></border>
  </borders>
  <cellStyleXfs count="1">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0"/>
  </cellStyleXfs>
  <cellXfs count="2">
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>
  </cellXfs>
</styleSheet>"""

    sst_entries = "".join(f"<si><t>{saxutils.escape(s)}</t></si>" for s in strings)
    sst_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(strings)}" uniqueCount="{len(strings)}">
{sst_entries}
</sst>"""

    def col_name(n):
        res = ""
        while n > 0:
            n, rem = divmod(n - 1, 26)
            res = chr(65 + rem) + res
        return res

    sheet_rows = []
    h_cells = "".join(f'<c r="{col_name(c+1)}1" t="s" s="1"><v>{get_str_idx(h)}</v></c>' for c, h in enumerate(matrix_headers))
    sheet_rows.append(f'<row r="1">{h_cells}</row>')

    for r_idx, row in enumerate(rows, start=2):
        cells = "".join(f'<c r="{col_name(c+1)}{r_idx}" t="s" s="0"><v>{get_str_idx(val)}</v></c>' for c, val in enumerate(row))
        sheet_rows.append(f'<row r="{r_idx}">{cells}</row>')

    sheet_data = "".join(sheet_rows)
    sheet_xml = f"""<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <sheetData>
    {sheet_data}
  </sheetData>
</worksheet>"""

    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types)
        z.writestr('_rels/.rels', root_rels)
        z.writestr('xl/_rels/workbook.xml.rels', wb_rels)
        z.writestr('xl/workbook.xml', wb_xml)
        z.writestr('xl/styles.xml', styles_xml)
        z.writestr('xl/sharedStrings.xml', sst_xml)
        z.writestr('xl/worksheets/sheet1.xml', sheet_xml)
    print(f"Generated Matrix XLSX: {filename}")

export_audit_csv("/home/faiza/Punjabi_HARP/REFERENCE_AUDIT.csv")
export_audit_xlsx("/home/faiza/Punjabi_HARP/REFERENCE_AUDIT.xlsx")
export_matrix_csv("/home/faiza/Punjabi_HARP/PAPER_MATRIX.csv")
export_matrix_xlsx("/home/faiza/Punjabi_HARP/PAPER_MATRIX.xlsx")
