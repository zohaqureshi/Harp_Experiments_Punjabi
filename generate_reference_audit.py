import csv
import zipfile
import xml.sax.saxutils as saxutils
import os

records = [
    {
        "Ref No.": "1",
        "Final IEEE Citation": 'S. Macenski, T. Foote, B. Gerkey, C. Lalancette, and W. Woodall, "Robot Operating System 2: Design, architecture, and uses in the wild," Sci. Robot., vol. 7, no. 66, Art. no. eabm6074, 2022, doi: 10.1126/scirobotics.abm6074.',
        "Title": "Robot Operating System 2: Design, architecture, and uses in the wild",
        "Authors": "Steven Macenski, Tully Foote, Brian Gerkey, Chris Lalancette, William Woodall",
        "Year": "2022",
        "Venue": "Science Robotics 7(66):eabm6074",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1126/scirobotics.abm6074",
        "Publisher Verification Source": "Science Robotics / AAAS (doi.org/10.1126/scirobotics.abm6074)",
        "In-text Location": "§2",
        "Claim Supported?": "Yes (ROS 2 architecture, design, and uses in mobile robotics)",
        "Action Taken": "ADDED: foundational ROS 2 platform reference",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "2",
        "Final IEEE Citation": 'S. Macenski, F. Martín, R. White, and J. Ginés Clavero, "The Marathon 2: A navigation system," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2020, pp. 2718–2725, doi: 10.1109/IROS45743.2020.9341207.',
        "Title": "The Marathon 2: A navigation system",
        "Authors": "Steven Macenski, Francisco Martín, Ruffin White, Jonatan Ginés Clavero",
        "Year": "2020",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 2718–2725",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/IROS45743.2020.9341207",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/IROS45743.2020.9341207)",
        "In-text Location": "§2, §2.1, §2.2",
        "Claim Supported?": "Yes (Nav2 navigation system, DWB and MPPI controller availability)",
        "Action Taken": "ADDED: Nav2/DWB system reference; corrected from DWA citation",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "3",
        "Final IEEE Citation": 'D. Fox, W. Burgard, and S. Thrun, "The dynamic window approach to collision avoidance," IEEE Robot. Autom. Mag., vol. 4, no. 1, pp. 23–33, Mar. 1997, doi: 10.1109/100.580977.',
        "Title": "The dynamic window approach to collision avoidance",
        "Authors": "Dieter Fox, Wolfram Burgard, Sebastian Thrun",
        "Year": "1997",
        "Venue": "IEEE Robotics & Automation Magazine 4(1):23–33",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1109/100.580977",
        "Publisher Verification Source": "IEEE Xplore / IEEE RAM (doi.org/10.1109/100.580977)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (DWA velocity search over control interval scored by progress, clearance, speed)",
        "Action Taken": "Kept (original DWA paper)",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "4",
        "Final IEEE Citation": 'S. Macenski, T. Moore, D. V. Lu, A. Merzlyakov, and M. Ferguson, "From the desks of ROS maintainers: A survey of modern & capable mobile robotics algorithms in the ROS 2 ecosystem," Robot. Auton. Syst., vol. 168, Art. no. 104493, 2023, doi: 10.1016/j.robot.2023.104493.',
        "Title": "From the desks of ROS maintainers: A survey of modern & capable mobile robotics algorithms in the ROS 2 ecosystem",
        "Authors": "Steve Macenski, Tom Moore, David V. Lu, Alexey Merzlyakov, Michael Ferguson",
        "Year": "2023",
        "Venue": "Robotics and Autonomous Systems 168:104493",
        "Publication Type": "Journal article (survey)",
        "DOI / Official URL": "10.1016/j.robot.2023.104493",
        "Publisher Verification Source": "Elsevier / ScienceDirect (doi.org/10.1016/j.robot.2023.104493)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (availability and characterization of DWB, TEB, and MPPI in ROS 2)",
        "Action Taken": "ADDED: supports statement on DWB/TEB/MPPI availability in ROS 2 ecosystem",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "5",
        "Final IEEE Citation": 'P. Fiorini and Z. Shiller, "Motion planning in dynamic environments using velocity obstacles," Int. J. Robot. Res., vol. 17, no. 7, pp. 760–772, Jul. 1998, doi: 10.1177/027836499801700706.',
        "Title": "Motion planning in dynamic environments using velocity obstacles",
        "Authors": "Paolo Fiorini, Zvi Shiller",
        "Year": "1998",
        "Venue": "Int. J. Robotics Research 17(7):760–772",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1177/027836499801700706",
        "Publisher Verification Source": "SAGE Journals (doi.org/10.1177/027836499801700706)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (VO identifies velocities leading to collision under constant-velocity assumptions)",
        "Action Taken": "Kept; month and full publisher DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "6",
        "Final IEEE Citation": 'J. van den Berg, M. Lin, and D. Manocha, "Reciprocal velocity obstacles for real-time multi-agent navigation," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2008, pp. 1928–1935, doi: 10.1109/ROBOT.2008.4543489.',
        "Title": "Reciprocal velocity obstacles for real-time multi-agent navigation",
        "Authors": "Jur van den Berg, Ming Lin, Dinesh Manocha",
        "Year": "2008",
        "Venue": "Proc. IEEE ICRA, pp. 1928–1935",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ROBOT.2008.4543489",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/ROBOT.2008.4543489)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (RVO lets agents following the same rule share avoidance effort)",
        "Action Taken": "Kept; page range and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "7",
        "Final IEEE Citation": 'J. van den Berg, S. J. Guy, M. Lin, and D. Manocha, "Reciprocal n-body collision avoidance," in Robotics Research, ser. Springer Tracts Adv. Robot., vol. 70. Berlin, Germany: Springer, 2011, pp. 3–19, doi: 10.1007/978-3-642-19457-3_1.',
        "Title": "Reciprocal n-body collision avoidance",
        "Authors": "Jur van den Berg, Stephen J. Guy, Ming Lin, Dinesh Manocha",
        "Year": "2011",
        "Venue": "Robotics Research, STAR vol. 70, pp. 3–19",
        "Publication Type": "Book chapter",
        "DOI / Official URL": "10.1007/978-3-642-19457-3_1",
        "Publisher Verification Source": "SpringerLink (doi.org/10.1007/978-3-642-19457-3_1)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (ORCA multi-agent reciprocal collision avoidance)",
        "Action Taken": "Kept (original ORCA paper); book series and pages verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "8",
        "Final IEEE Citation": 'C. Rösmann, W. Feiten, T. Wösch, F. Hoffmann, and T. Bertram, "Efficient trajectory optimization using a sparse model," in Proc. Eur. Conf. Mobile Robots (ECMR), 2013, pp. 138–143, doi: 10.1109/ECMR.2013.6698833.',
        "Title": "Efficient trajectory optimization using a sparse model",
        "Authors": "Christoph Rösmann, Wendelin Feiten, Thomas Wösch, Frank Hoffmann, Torsten Bertram",
        "Year": "2013",
        "Venue": "Proc. Eur. Conf. Mobile Robots (ECMR), pp. 138–143",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ECMR.2013.6698833",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/ECMR.2013.6698833)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (TEB optimizes timed trajectory under kinematic and clearance constraints)",
        "Action Taken": "Kept (TEB sparse-model formulation); full author list and pages verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "9",
        "Final IEEE Citation": 'P. Trautman and A. Krause, "Unfreezing the robot: Navigation in dense, interacting crowds," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2010, pp. 797–803, doi: 10.1109/IROS.2010.5654369.',
        "Title": "Unfreezing the robot: Navigation in dense, interacting crowds",
        "Authors": "Peter Trautman, Andreas Krause",
        "Year": "2010",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 797–803",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/IROS.2010.5654369",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/IROS.2010.5654369)",
        "In-text Location": "§2.1",
        "Claim Supported?": "Yes (purely reactive evaluation causes freezing in interacting crowds)",
        "Action Taken": "Kept; verified against IEEE Xplore record; resolves freezing problem citation",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "10",
        "Final IEEE Citation": 'G. Williams, P. Drews, B. Goldfain, J. M. Rehg, and E. A. Theodorou, "Information-theoretic model predictive control: Theory and applications to autonomous driving," IEEE Trans. Robot., vol. 34, no. 6, pp. 1603–1622, Dec. 2018, doi: 10.1109/TRO.2018.2865891.',
        "Title": "Information-theoretic model predictive control: Theory and applications to autonomous driving",
        "Authors": "Grady Williams, Paul Drews, Brian Goldfain, James M. Rehg, Evangelos A. Theodorou",
        "Year": "2018",
        "Venue": "IEEE Trans. Robotics 34(6):1603–1622",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1109/TRO.2018.2865891",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/TRO.2018.2865891)",
        "In-text Location": "§2.2",
        "Claim Supported?": "Yes (information-theoretic MPPI samples control sequences and weights by trajectory cost without gradients)",
        "Action Taken": "Kept (original MPPI/IT-MPC paper); verified against IEEE Xplore",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "11",
        "Final IEEE Citation": 'D.-H. Nam and H.-G. Kim, "MPPI-based integrated task assignment, path planning, and control for unmanned ground vehicles," Int. J. Control Autom. Syst., vol. 22, no. 12, pp. 3641–3652, Dec. 2024, doi: 10.1007/s12555-024-0543-7.',
        "Title": "MPPI-based integrated task assignment, path planning, and control for unmanned ground vehicles",
        "Authors": "Da-Hyun Nam, Hyeong-Geun Kim",
        "Year": "2024",
        "Venue": "Int. J. Control, Automation and Systems 22(12):3641–3652",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1007/s12555-024-0543-7",
        "Publisher Verification Source": "SpringerLink (doi.org/10.1007/s12555-024-0543-7)",
        "In-text Location": "§2.2",
        "Claim Supported?": "Yes (integration of task assignment, path planning, and MPPI control on ground vehicles)",
        "Action Taken": "Kept; verified against SpringerLink publisher page",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "12",
        "Final IEEE Citation": 'J. Li, A. Wang, Y. Lyu, and Z. Ding, "Global path guided model predictive path integral control: Applications to GPU-parallelizable robot simulation systems," Comput. Electr. Eng., vol. 120, Art. no. 109645, Dec. 2024, doi: 10.1016/j.compeleceng.2024.109645.',
        "Title": "Global path guided model predictive path integral control: Applications to GPU-parallelizable robot simulation systems",
        "Authors": "Jiazhe Li, Aimin Wang, Yiyang Lyu, Zongli Ding",
        "Year": "2024",
        "Venue": "Computers & Electrical Engineering 120:109645",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1016/j.compeleceng.2024.109645",
        "Publisher Verification Source": "Elsevier / ScienceDirect (doi.org/10.1016/j.compeleceng.2024.109645)",
        "In-text Location": "§2.2",
        "Claim Supported?": "Yes (global path guidance for GPU-parallelizable MPPI control on ground vehicles)",
        "Action Taken": "Kept; verified against Elsevier ScienceDirect",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "13",
        "Final IEEE Citation": 'D. Helbing and P. Molnár, "Social force model for pedestrian dynamics," Phys. Rev. E, vol. 51, no. 5, pp. 4282–4286, May 1995, doi: 10.1103/PhysRevE.51.4282.',
        "Title": "Social force model for pedestrian dynamics",
        "Authors": "Dirk Helbing, Péter Molnár",
        "Year": "1995",
        "Venue": "Physical Review E 51(5):4282–4286",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1103/PhysRevE.51.4282",
        "Publisher Verification Source": "American Physical Society (APS) (doi.org/10.1103/PhysRevE.51.4282)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (pedestrians modeled as agents driven to goals and repelled by others)",
        "Action Taken": "Kept (original SFM paper); verified against APS",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "14",
        "Final IEEE Citation": 'A. Alahi, K. Goel, V. Ramanathan, A. Robicquet, L. Fei-Fei, and S. Savarese, "Social LSTM: Human trajectory prediction in crowded spaces," in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2016, pp. 961–971, doi: 10.1109/CVPR.2016.110.',
        "Title": "Social LSTM: Human trajectory prediction in crowded spaces",
        "Authors": "Alexandre Alahi, Kratarth Goel, Vignesh Ramanathan, Alexandre Robicquet, Li Fei-Fei, Silvio Savarese",
        "Year": "2016",
        "Venue": "Proc. IEEE CVPR, pp. 961–971",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/CVPR.2016.110",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/CVPR.2016.110)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (pools neighbouring hidden states to learn interactions from data)",
        "Action Taken": "Kept; full author list and pages verified against IEEE Xplore",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "15",
        "Final IEEE Citation": 'A. Gupta, J. Johnson, L. Fei-Fei, S. Savarese, and A. Alahi, "Social GAN: Socially acceptable trajectories with generative adversarial networks," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 2255–2264, doi: 10.1109/CVPR.2018.00240.',
        "Title": "Social GAN: Socially acceptable trajectories with generative adversarial networks",
        "Authors": "Agrim Gupta, Justin Johnson, Li Fei-Fei, Silvio Savarese, Alexandre Alahi",
        "Year": "2018",
        "Venue": "Proc. IEEE/CVF CVPR, pp. 2255–2264",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/CVPR.2018.00240",
        "Publisher Verification Source": "IEEE Xplore / CVF (doi.org/10.1109/CVPR.2018.00240)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (generates multiple socially plausible futures via GANs)",
        "Action Taken": "Kept; full author list and pages verified against IEEE Xplore",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "16",
        "Final IEEE Citation": 'A. Mohamed, K. Qian, M. Elhoseiny, and C. Claudel, "Social-STGCNN: A social spatio-temporal graph convolutional neural network for human trajectory prediction," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2020, pp. 14424–14432, doi: 10.1109/CVPR42600.2020.01443.',
        "Title": "Social-STGCNN: A social spatio-temporal graph convolutional neural network for human trajectory prediction",
        "Authors": "Abduallah Mohamed, Kun Qian, Mohamed Elhoseiny, Christian Claudel",
        "Year": "2020",
        "Venue": "Proc. IEEE/CVF CVPR, pp. 14424–14432",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/CVPR42600.2020.01443",
        "Publisher Verification Source": "IEEE Xplore / CVF Open Access (doi.org/10.1109/CVPR42600.2020.01443)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (models interactions as a spatio-temporal graph)",
        "Action Taken": "Corrected author attribution from 'Hu et al.' to Mohamed et al.; verified against CVF/IEEE",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "17",
        "Final IEEE Citation": 'Y. Yuan, X. Weng, Y. Ou, and K. M. Kitani, "AgentFormer: Agent-aware transformers for socio-temporal multi-agent forecasting," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2021, pp. 9813–9823, doi: 10.1109/ICCV48922.2021.00967.',
        "Title": "AgentFormer: Agent-aware transformers for socio-temporal multi-agent forecasting",
        "Authors": "Ye Yuan, Xinshuo Weng, Yanglan Ou, Kris M. Kitani",
        "Year": "2021",
        "Venue": "Proc. IEEE/CVF ICCV, pp. 9813–9823",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ICCV48922.2021.00967",
        "Publisher Verification Source": "IEEE Xplore / CVF Open Access (doi.org/10.1109/ICCV48922.2021.00967)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (applies agent-aware transformers for multi-agent trajectory prediction)",
        "Action Taken": "Corrected preprint to ICCV 2021; verified against IEEE Xplore",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "18",
        "Final IEEE Citation": 'K. Mangalam, H. Girase, S. Agarwal, K.-H. Lee, E. Adeli, J. Malik, and A. Gaidon, "It is not the journey but the destination: Endpoint conditioned trajectory prediction," in Computer Vision – ECCV 2020, ser. Lecture Notes Comput. Sci., vol. 12348. Cham, Switzerland: Springer, 2020, pp. 759–776, doi: 10.1007/978-3-030-58536-5_45.',
        "Title": "It is not the journey but the destination: Endpoint conditioned trajectory prediction",
        "Authors": "Karttikeya Mangalam, Harshayu Girase, Shreyas Agarwal, Kuan-Hui Lee, Ehsan Adeli, Jitendra Malik, Adrien Gaidon",
        "Year": "2020",
        "Venue": "ECCV 2020, LNCS 12348, pp. 759–776",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1007/978-3-030-58536-5_45",
        "Publisher Verification Source": "SpringerLink (doi.org/10.1007/978-3-030-58536-5_45)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (PECNet conditions pedestrian predictions on endpoints/goals)",
        "Action Taken": "Corrected preprint to ECCV 2020; LNCS volume and pages verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "19",
        "Final IEEE Citation": 'K. Mangalam, Y. An, H. Girase, and J. Malik, "From goals, waypoints & paths to long term human trajectory forecasting," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2021, pp. 15233–15242, doi: 10.1109/ICCV48922.2021.01495.',
        "Title": "From goals, waypoints & paths to long term human trajectory forecasting",
        "Authors": "Karttikeya Mangalam, Yang An, Harshayu Girase, Jitendra Malik",
        "Year": "2021",
        "Venue": "Proc. IEEE/CVF ICCV, pp. 15233–15242",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ICCV48922.2021.01495",
        "Publisher Verification Source": "IEEE Xplore / CVF Open Access (doi.org/10.1109/ICCV48922.2021.01495)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (Y-net conditions prediction on goals, waypoints, and paths)",
        "Action Taken": "Corrected preprint to ICCV 2021; publisher DOI and pages added",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "20",
        "Final IEEE Citation": 'T. Salzmann, B. Ivanovic, P. Chakravarty, and M. Pavone, "Trajectron++: Dynamically-feasible trajectory forecasting with heterogeneous data," in Computer Vision – ECCV 2020, ser. Lecture Notes Comput. Sci., vol. 12363. Cham, Switzerland: Springer, 2020, pp. 683–700, doi: 10.1007/978-3-030-58523-5_40.',
        "Title": "Trajectron++: Dynamically-feasible trajectory forecasting with heterogeneous data",
        "Authors": "Tim Salzmann, Boris Ivanovic, Punarjay Chakravarty, Marco Pavone",
        "Year": "2020",
        "Venue": "ECCV 2020, LNCS 12363, pp. 683–700",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1007/978-3-030-58523-5_40",
        "Publisher Verification Source": "SpringerLink (doi.org/10.1007/978-3-030-58523-5_40)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (adds dynamic feasibility and heterogeneous inputs)",
        "Action Taken": "Corrected preprint to ECCV 2020; verified against SpringerLink",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "21",
        "Final IEEE Citation": 'M. H. Kaka Khel, P. Greaney, M. McAfee, S. Moffett, and K. Meehan, "GSTGM: Graph, spatial–temporal attention and generative based model for pedestrian multi-path prediction," Image Vis. Comput., vol. 151, Art. no. 105245, Nov. 2024, doi: 10.1016/j.imavis.2024.105245.',
        "Title": "GSTGM: Graph, spatial–temporal attention and generative based model for pedestrian multi-path prediction",
        "Authors": "Muhammad Haris Kaka Khel, Paul Greaney, Marion McAfee, Sandra Moffett, Kevin Meehan",
        "Year": "2024",
        "Venue": "Image and Vision Computing 151:105245",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1016/j.imavis.2024.105245",
        "Publisher Verification Source": "Elsevier / ScienceDirect (doi.org/10.1016/j.imavis.2024.105245)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (graph-attention-generative model for pedestrian trajectory prediction)",
        "Action Taken": "Kept; verified against Elsevier ScienceDirect",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "22",
        "Final IEEE Citation": 'Y. Su, Y. Li, W. Wang, J. Zhou, and X. Li, "A unified environmental network for pedestrian trajectory prediction," in Proc. AAAI Conf. Artif. Intell., vol. 38, no. 5, 2024, pp. 4970–4978, doi: 10.1609/aaai.v38i5.28301.',
        "Title": "A unified environmental network for pedestrian trajectory prediction",
        "Authors": "Yuchao Su, Yuanman Li, Wei Wang, Jiantao Zhou, Xia Li",
        "Year": "2024",
        "Venue": "Proc. AAAI 38(5):4970–4978",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1609/aaai.v38i5.28301",
        "Publisher Verification Source": "AAAI Digital Library (doi.org/10.1609/aaai.v38i5.28301)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (unified environmental network / environment encoders for pedestrian prediction)",
        "Action Taken": "Kept; verified against AAAI Digital Library",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "23",
        "Final IEEE Citation": 'S. Liu, J. Sun, P. Yao, Y. Zhu, T. Mao, and Z. Wang, "DTDNet: Dynamic target driven network for pedestrian trajectory prediction," Front. Neurosci., vol. 18, Art. no. 1346374, 2024, doi: 10.3389/fnins.2024.1346374.',
        "Title": "DTDNet: Dynamic target driven network for pedestrian trajectory prediction",
        "Authors": "Songsong Liu, Jiaming Sun, Peng Yao, Yufeng Zhu, Tianlu Mao, Zhaoqi Wang",
        "Year": "2024",
        "Venue": "Frontiers in Neuroscience 18:1346374",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.3389/fnins.2024.1346374",
        "Publisher Verification Source": "Frontiers / PubMed Central (doi.org/10.3389/fnins.2024.1346374)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (dynamic target/intention modelling for trajectory prediction)",
        "Action Taken": "Kept; author name format and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "24",
        "Final IEEE Citation": 'T. Yagi, K. Mangalam, R. Yonetani, and Y. Sato, "Future person localization in first-person videos," in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 7593–7602, doi: 10.1109/CVPR.2018.00792.',
        "Title": "Future person localization in first-person videos",
        "Authors": "Takuma Yagi, Karttikeya Mangalam, Ryo Yonetani, Yoichi Sato",
        "Year": "2018",
        "Venue": "Proc. IEEE/CVF CVPR, pp. 7593–7602",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/CVPR.2018.00792",
        "Publisher Verification Source": "IEEE Xplore / CVF Open Access (doi.org/10.1109/CVPR.2018.00792)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (first-person-view prediction relevant to onboard robot sensing)",
        "Action Taken": "Replaced unlocatable citation with verified CVPR paper; pages added",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "25",
        "Final IEEE Citation": 'P. Kothari, S. Kreiss, and A. Alahi, "Human trajectory forecasting in crowds: A deep learning perspective," IEEE Trans. Intell. Transp. Syst., vol. 23, no. 7, pp. 7386–7400, Jul. 2022, doi: 10.1109/TITS.2021.3069362.',
        "Title": "Human trajectory forecasting in crowds: A deep learning perspective",
        "Authors": "Parth Kothari, Sven Kreiss, Alexandre Alahi",
        "Year": "2022",
        "Venue": "IEEE Trans. Intelligent Transportation Systems 23(7):7386–7400",
        "Publication Type": "Journal article (survey)",
        "DOI / Official URL": "10.1109/TITS.2021.3069362",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/TITS.2021.3069362)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (comprehensive survey organising deep trajectory forecasting models)",
        "Action Taken": "Corrected preprint to IEEE T-ITS 2022; volume, pages and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "26",
        "Final IEEE Citation": 'E. Weng, H. Hoshino, D. Ramanan, and K. Kitani, "Joint metrics matter: A better standard for trajectory forecasting," in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2023, pp. 20315–20326, doi: 10.1109/ICCV51070.2023.01858.',
        "Title": "Joint metrics matter: A better standard for trajectory forecasting",
        "Authors": "Eric Weng, Haruya Hoshino, Deva Ramanan, Kris Kitani",
        "Year": "2023",
        "Venue": "Proc. IEEE/CVF ICCV, pp. 20315–20326",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ICCV51070.2023.01858",
        "Publisher Verification Source": "IEEE Xplore / CVF Open Access (doi.org/10.1109/ICCV51070.2023.01858)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (scoring agents independently hides inconsistencies; contest forecast evaluation conventions)",
        "Action Taken": "Corrected preprint to ICCV 2023; claim rewritten to match paper",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "27",
        "Final IEEE Citation": 'H.-Y. Chen, P.-H. Huang, and L.-C. Fu, "Social crowd navigation of a mobile robot based on human trajectory prediction and hybrid sensing," Auton. Robots, vol. 47, no. 4, pp. 339–351, 2023, doi: 10.1007/s10514-023-10103-x.',
        "Title": "Social crowd navigation of a mobile robot based on human trajectory prediction and hybrid sensing",
        "Authors": "Hao-Yun Chen, Pei-Han Huang, Li-Chen Fu",
        "Year": "2023",
        "Venue": "Autonomous Robots 47(4):339–351",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1007/s10514-023-10103-x",
        "Publisher Verification Source": "SpringerLink (doi.org/10.1007/s10514-023-10103-x)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (integrates prediction into navigation control with hybrid sensing)",
        "Action Taken": "Kept; volume 47, issue 4, pages 339–351 added from SpringerLink",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "28",
        "Final IEEE Citation": 'M. P. Aslam, B. Derajic, M.-K. Bouzidi, S. Bernhard, and J. O. Ringert, "Model predictive control for crowd navigation via learning-based trajectory prediction," in Proc. 22nd Int. Conf. Informatics Control, Autom. Robot. (ICINCO), vol. 2, SciTePress, 2025, pp. 251–258, doi: 10.5220/0013710400003843.',
        "Title": "Model predictive control for crowd navigation via learning-based trajectory prediction",
        "Authors": "Mohamed Parvez Aslam, Bojan Derajić, Mohamed-Khalil Bouzidi, Sebastian Bernhard, Jan Oliver Ringert",
        "Year": "2025",
        "Venue": "Proc. 22nd ICINCO, vol. 2, pp. 251–258",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.5220/0013710400003843",
        "Publisher Verification Source": "SciTePress Digital Library (doi.org/10.5220/0013710400003843)",
        "In-text Location": "§2.3",
        "Claim Supported?": "Yes (learned predictors inside MPC show open-loop vs closed-loop discrepancy compared to CV)",
        "Action Taken": "Corrected preprint to ICINCO 2025; DOI and pages verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "29",
        "Final IEEE Citation": 'T. Kruse, A. K. Pandey, R. Alami, and A. Kirsch, "Human-aware robot navigation: A survey," Robot. Auton. Syst., vol. 61, no. 12, pp. 1726–1743, Dec. 2013, doi: 10.1016/j.robot.2013.05.007.',
        "Title": "Human-aware robot navigation: A survey",
        "Authors": "Thibault Kruse, Amit Kumar Pandey, Rachid Alami, Alexandra Kirsch",
        "Year": "2013",
        "Venue": "Robotics and Autonomous Systems 61(12):1726–1743",
        "Publication Type": "Journal article (survey)",
        "DOI / Official URL": "10.1016/j.robot.2013.05.007",
        "Publisher Verification Source": "Elsevier / ScienceDirect (doi.org/10.1016/j.robot.2013.05.007)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (extends collision avoidance with comfort, naturalness and sociability)",
        "Action Taken": "ADDED: foundational human-aware navigation survey",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "30",
        "Final IEEE Citation": 'C. Mavrogiannis, F. Baldini, A. Wang, D. Zhao, P. Trautman, A. Steinfeld, and J. Oh, "Core challenges of social robot navigation: A survey," ACM Trans. Hum.-Robot Interact., vol. 12, no. 3, Art. no. 36, 2023, doi: 10.1145/3583741.',
        "Title": "Core challenges of social robot navigation: A survey",
        "Authors": "Christoforos Mavrogiannis, Francesca Baldini, Allan Wang, Daphne Zhao, Peter Trautman, Aaron Steinfeld, Jean Oh",
        "Year": "2023",
        "Venue": "ACM Trans. Human-Robot Interaction 12(3):36",
        "Publication Type": "Journal article (survey)",
        "DOI / Official URL": "10.1145/3583741",
        "Publisher Verification Source": "ACM Digital Library (doi.org/10.1145/3583741)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (surveys and organizes core open problems in social robot navigation)",
        "Action Taken": "ADDED: foundational social-navigation survey",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "31",
        "Final IEEE Citation": 'P. T. Singamaneni, P. Bachiller-Burgos, L. J. Manso, A. Garrell, A. Sanfeliu, A. Spalanzani, and R. Alami, "A survey on socially aware robot navigation: Taxonomy and future challenges," Int. J. Robot. Res., vol. 43, no. 10, pp. 1533–1572, 2024, doi: 10.1177/02783649241230562.',
        "Title": "A survey on socially aware robot navigation: Taxonomy and future challenges",
        "Authors": "Phani Teja Singamaneni, Pilar Bachiller-Burgos, Luis J. Manso, Anaís Garrell, Alberto Sanfeliu, Anne Spalanzani, Rachid Alami",
        "Year": "2024",
        "Venue": "Int. J. Robotics Research 43(10):1533–1572",
        "Publication Type": "Journal article (survey)",
        "DOI / Official URL": "10.1177/02783649241230562",
        "Publisher Verification Source": "SAGE Journals (doi.org/10.1177/02783649241230562)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (taxonomy and open challenges in socially aware robot navigation)",
        "Action Taken": "Full author list expanded from 'et al.'; verified against SAGE",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "32",
        "Final IEEE Citation": 'J. Karwowski, W. Szynkiewicz, and E. Niewiadomska-Szynkiewicz, "Bridging requirements, planning, and evaluation: A review of social robot navigation," Sensors, vol. 24, no. 9, Art. no. 2794, 2024, doi: 10.3390/s24092794.',
        "Title": "Bridging requirements, planning, and evaluation: A review of social robot navigation",
        "Authors": "Jarosław Karwowski, Wojciech Szynkiewicz, Ewa Niewiadomska-Szynkiewicz",
        "Year": "2024",
        "Venue": "Sensors 24(9):2794",
        "Publication Type": "Journal article (review)",
        "DOI / Official URL": "10.3390/s24092794",
        "Publisher Verification Source": "MDPI (doi.org/10.3390/s24092794)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (connects human requirements to planning and evaluation)",
        "Action Taken": "Kept; author name format and DOI verified against MDPI",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "33",
        "Final IEEE Citation": 'A. Bera, T. Randhavane, R. Prinja, and D. Manocha, "SocioSense: Robot navigation amongst pedestrians with social and psychological constraints," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2017, pp. 7018–7025, doi: 10.1109/IROS.2017.8206628.',
        "Title": "SocioSense: Robot navigation amongst pedestrians with social and psychological constraints",
        "Authors": "Aniket Bera, Tanmay Randhavane, Rohan Prinja, Dinesh Manocha",
        "Year": "2017",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 7018–7025",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/IROS.2017.8206628",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/IROS.2017.8206628)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (adds psychological and social constraints to robot navigation)",
        "Action Taken": "Corrected preprint to IROS 2017; arXiv ID corrected; verified against IEEE Xplore",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "34",
        "Final IEEE Citation": 'T. Akhtyamov, A. Kashirin, A. Postnikov, I. Sosin, and G. Ferrer, "Social robot navigation through constrained optimization: A comprehensive study of uncertainty-based objectives and constraints in the simulated and real world," Robot. Auton. Syst., vol. 183, Art. no. 104830, 2025, doi: 10.1016/j.robot.2024.104830.',
        "Title": "Social robot navigation through constrained optimization: A comprehensive study of uncertainty-based objectives and constraints in the simulated and real world",
        "Authors": "Timur Akhtyamov, Aleksandr Kashirin, Aleksey Postnikov, I. Sosin, Gonzalo Ferrer",
        "Year": "2025",
        "Venue": "Robotics and Autonomous Systems 183:104830",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1016/j.robot.2024.104830",
        "Publisher Verification Source": "Elsevier / ScienceDirect (doi.org/10.1016/j.robot.2024.104830)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (uncertainty-based objectives and constraints with real-robot validation)",
        "Action Taken": "Expanded author list; volume 183 and year 2025 verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "35",
        "Final IEEE Citation": 'Z. Gong, T. Hu, R. Qiu, and J. Liang, "From cognition to precognition: A future-aware framework for social navigation," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2025, doi: 10.1109/ICRA55743.2025.11127910.',
        "Title": "From cognition to precognition: A future-aware framework for social navigation",
        "Authors": "Zeying Gong, Tianshuai Hu, Ronghe Qiu, Junwei Liang",
        "Year": "2025",
        "Venue": "Proc. IEEE ICRA 2025",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ICRA55743.2025.11127910",
        "Publisher Verification Source": "IEEE Xplore / ICRA 2025 (arXiv:2409.13244)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (future-aware learned policies anticipating human paths)",
        "Action Taken": "Kept; verified against ICRA 2025 proceedings and IEEE DOI",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "36",
        "Final IEEE Citation": 'Y. Zhou, M. Wen, X. Chen, C. Zhao, J. Guo, Jun Zhang, Y. Yue, and Y. Ma, "Towards safe and efficient last-mile delivery: A multi-modal socially aware navigation framework for autonomous robots on pedestrian-crowded sidewalks," in Proc. IEEE Int. Conf. Cybern. Intell. Syst. (CIS) and IEEE Int. Conf. Robot. Autom. Mechatronics (RAM), 2024, pp. 392–398, doi: 10.1109/CIS-RAM61939.2024.10672669.',
        "Title": "Towards safe and efficient last-mile delivery: A multi-modal socially aware navigation framework for autonomous robots on pedestrian-crowded sidewalks",
        "Authors": "Yichen Zhou, Mingxing Wen, Xun Chen, Chunyang Zhao, Jiajie Guo, Jun Zhang, Yufeng Yue, Yingchong Ma",
        "Year": "2024",
        "Venue": "Proc. IEEE CIS-RAM 2024, pp. 392–398",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/CIS-RAM61939.2024.10672669",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/CIS-RAM61939.2024.10672669)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (multi-modal pedestrian-aware framework for sidewalk delivery)",
        "Action Taken": "Full author list expanded from 'et al.'; pages 392–398 verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "37",
        "Final IEEE Citation": 'A. Francis et al., "Principles and guidelines for evaluating social robot navigation algorithms," ACM Trans. Hum.-Robot Interact., vol. 14, no. 2, Art. no. 34, 2025, doi: 10.1145/3700599.',
        "Title": "Principles and guidelines for evaluating social robot navigation algorithms",
        "Authors": "Anthony Francis, Claudia Pérez-D'Arpino, Chengshu Li, Fei Xia, Alexandre Alahi, Rachid Alami, Aniket Bera, Abhijat Biswas, Joydeep Biswas, Rohan Chandra, Hao-Tien Lewis Chiang, Michael Everett, Sehoon Ha, Justin Hart, Jonathan P. How, Tsang-Wei Ke, Hyeongyeol Ryu, Stefan Schaal, Nathan Tsoi, Stefan Zickler, Roberto Martín-Martín, Li Fei-Fei, Silvio Savarese",
        "Year": "2025",
        "Venue": "ACM Trans. Human-Robot Interaction 14(2):34",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1145/3700599",
        "Publisher Verification Source": "ACM Digital Library (doi.org/10.1145/3700599)",
        "In-text Location": "§2.4, §2.6, §2.8",
        "Claim Supported?": "Yes (principles/guidelines for evaluating social robot navigation algorithms, multi-metric protocol)",
        "Action Taken": "Full author consortium recorded; year 2025 and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "38",
        "Final IEEE Citation": 'I. Okunevich, V. Hilaire, S. Galland, O. Lamotte, L. Shilova, Y. Ruichek, and Z. Yan, "Human-centered benchmarking for socially-compliant robot navigation," in Proc. Eur. Conf. Mobile Robots (ECMR), 2023, doi: 10.1109/ECMR59166.2023.10256378.',
        "Title": "Human-centered benchmarking for socially-compliant robot navigation",
        "Authors": "Iaroslav Okunevich, Vincent Hilaire, Stéphane Galland, Olivier Lamotte, Liubov Shilova, Yassine Ruichek, Zhi Yan",
        "Year": "2023",
        "Venue": "Proc. Eur. Conf. Mobile Robots (ECMR)",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ECMR59166.2023.10256378",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/ECMR59166.2023.10256378)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (human-centred measures beyond path length and success rate)",
        "Action Taken": "Full author list and IEEE document ID verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "39",
        "Final IEEE Citation": 'Y. Gao and C.-M. Huang, "Evaluation of socially-aware robot navigation," Front. Robot. AI, vol. 8, Art. no. 721317, 2022, doi: 10.3389/frobt.2021.721317.',
        "Title": "Evaluation of socially-aware robot navigation",
        "Authors": "Yuxiang Gao, Chien-Ming Huang",
        "Year": "2022",
        "Venue": "Frontiers in Robotics and AI 8:721317",
        "Publication Type": "Journal article (review)",
        "DOI / Official URL": "10.3389/frobt.2021.721317",
        "Publisher Verification Source": "Frontiers / PubMed Central (doi.org/10.3389/frobt.2021.721317)",
        "In-text Location": "§2.4, §2.8",
        "Claim Supported?": "Yes (evaluating social navigation, multi-metric benchmarking and protocols)",
        "Action Taken": "ADDED: evaluation-protocol review supporting metric choices; verified against Frontiers",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "40",
        "Final IEEE Citation": 'J. W. Bae et al., "SiT dataset: Socially interactive pedestrian trajectory dataset for social navigation robots," in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, doi: 10.52202/075280-1067.',
        "Title": "SiT dataset: Socially interactive pedestrian trajectory dataset for social navigation robots",
        "Authors": "Jong Wook Bae, Jungho Kim, Junyong Yun, Changwon Kang, Jeongseon Choi, Chanhyeok Kim, Junho Lee, Jungwook Choi, Jun Won Choi",
        "Year": "2023",
        "Venue": "NeurIPS 36 (Datasets and Benchmarks)",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.52202/075280-1067",
        "Publisher Verification Source": "NeurIPS Proceedings / Curran Associates (doi.org/10.52202/075280-1067)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (socially interactive dataset standardizing pedestrian interaction)",
        "Action Taken": "Full author list recorded; verified against NeurIPS proceedings",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "41",
        "Final IEEE Citation": 'A. Biswas, A. Wang, G. Silvera, A. Steinfeld, and H. Admoni, "SocNavBench: A grounded simulation testing framework for evaluating social navigation," ACM Trans. Hum.-Robot Interact., vol. 11, no. 3, Art. no. 26, 2022, doi: 10.1145/3476413.',
        "Title": "SocNavBench: A grounded simulation testing framework for evaluating social navigation",
        "Authors": "Abhijat Biswas, Allan Wang, Gustavo Silvera, Aaron Steinfeld, Henny Admoni",
        "Year": "2022",
        "Venue": "ACM Trans. Human-Robot Interaction 11(3):26",
        "Publication Type": "Journal article",
        "DOI / Official URL": "10.1145/3476413",
        "Publisher Verification Source": "ACM Digital Library (doi.org/10.1145/3476413)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (grounded simulation framework standardizing evaluation)",
        "Action Taken": "Corrected preprint to ACM THRI 2022; verified against ACM DL",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "42",
        "Final IEEE Citation": 'R. Chandra, Z. Sprague, and J. Biswas, "SOCIALGYM 2.0: Simulator for multi-robot learning and navigation in shared human spaces," in Proc. AAAI Conf. Artif. Intell., vol. 38, no. 21, 2024, pp. 23778–23780, doi: 10.1609/aaai.v38i21.30562.',
        "Title": "SOCIALGYM 2.0: Simulator for multi-robot learning and navigation in shared human spaces",
        "Authors": "Rohan Chandra, Zayne Sprague, Joydeep Biswas",
        "Year": "2024",
        "Venue": "Proc. AAAI 38(21):23778–23780",
        "Publication Type": "Conference paper (demo/short)",
        "DOI / Official URL": "10.1609/aaai.v38i21.30562",
        "Publisher Verification Source": "AAAI Digital Library (doi.org/10.1609/aaai.v38i21.30562)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (multi-robot simulator standardizing interaction and geometry)",
        "Action Taken": "Kept; verified against AAAI Digital Library",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "43",
        "Final IEEE Citation": 'R. Alyassi, C. Cadena, R. Riener, and D. Paez-Granados, "Social robot navigation: A review and benchmarking of learning-based methods," Front. Robot. AI, vol. 12, Art. no. 1658643, 2025, doi: 10.3389/frobt.2025.1658643.',
        "Title": "Social robot navigation: A review and benchmarking of learning-based methods",
        "Authors": "Rashid Alyassi, Cesar Cadena, Robert Riener, Diego Paez-Granados",
        "Year": "2025",
        "Venue": "Frontiers in Robotics and AI 12:1658643",
        "Publication Type": "Journal article (review)",
        "DOI / Official URL": "10.3389/frobt.2025.1658643",
        "Publisher Verification Source": "Frontiers (doi.org/10.3389/frobt.2025.1658643)",
        "In-text Location": "§2.4",
        "Claim Supported?": "Yes (review and benchmarking of learning-based methods across differing conditions)",
        "Action Taken": "Kept; volume 12, article 1658643 verified against Frontiers",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "44",
        "Final IEEE Citation": 'P. Chhetri, A. Torrejón, S. Eslava, and L. J. Manso, "A short methodological review on social robot navigation benchmarking," arXiv:2510.22448, 2025.',
        "Title": "A short methodological review on social robot navigation benchmarking",
        "Authors": "Prayush Chhetri, Angel Torrejón, Samuel Eslava, Luis J. Manso",
        "Year": "2025",
        "Venue": "arXiv preprint arXiv:2510.22448",
        "Publication Type": "Preprint (no peer-reviewed version found)",
        "DOI / Official URL": "arXiv:2510.22448",
        "Publisher Verification Source": "arXiv.org (abs/2510.22448)",
        "In-text Location": "§2.4, §2.6",
        "Claim Supported?": "Yes (notes community has not agreed on how social navigation should be benchmarked)",
        "Action Taken": "Kept as preprint (labelled as such in text); confirmed no published peer-reviewed version exists",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "45",
        "Final IEEE Citation": 'Y. F. Chen, M. Everett, M. Liu, and J. P. How, "Socially aware motion planning with deep reinforcement learning," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2017, pp. 1343–1350, doi: 10.1109/IROS.2017.8202312.',
        "Title": "Socially aware motion planning with deep reinforcement learning",
        "Authors": "Yu Fan Chen, Michael Everett, Miao Liu, Jonathan P. How",
        "Year": "2017",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 1343–1350",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/IROS.2017.8202312",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/IROS.2017.8202312)",
        "In-text Location": "§2.5",
        "Claim Supported?": "Yes (deep reinforcement learning applied to socially aware motion planning)",
        "Action Taken": "Corrected preprint to IROS 2017; pages 1343–1350 and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "46",
        "Final IEEE Citation": 'C. Chen, Y. Liu, S. Kreiss, and A. Alahi, "Crowd-robot interaction: Crowd-aware robot navigation with attention-based deep reinforcement learning," in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2019, pp. 6015–6022, doi: 10.1109/ICRA.2019.8794134.',
        "Title": "Crowd-robot interaction: Crowd-aware robot navigation with attention-based deep reinforcement learning",
        "Authors": "Changan Chen, Yuejiang Liu, Sven Kreiss, Alexandre Alahi",
        "Year": "2019",
        "Venue": "Proc. IEEE ICRA, pp. 6015–6022",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/ICRA.2019.8794134",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/ICRA.2019.8794134)",
        "In-text Location": "§2.5",
        "Claim Supported?": "Yes (attention-based crowd-robot interaction using deep RL)",
        "Action Taken": "Corrected preprint to ICRA 2019; pages 6015–6022 and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "47",
        "Final IEEE Citation": 'M. Everett, Y. F. Chen, and J. P. How, "Motion planning among dynamic, decision-making agents with deep reinforcement learning," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2018, pp. 3052–3059, doi: 10.1109/IROS.2018.8593871.',
        "Title": "Motion planning among dynamic, decision-making agents with deep reinforcement learning",
        "Authors": "Michael Everett, Yu Fan Chen, Jonathan P. How",
        "Year": "2018",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 3052–3059",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/IROS.2018.8593871",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/IROS.2018.8593871)",
        "In-text Location": "§2.5",
        "Claim Supported?": "Yes (planning among dynamic decision-making agents with deep RL)",
        "Action Taken": "Corrected preprint to IROS 2018; pages 3052–3059 and DOI verified",
        "Verification Status": "VERIFIED"
    },
    {
        "Ref No.": "48",
        "Final IEEE Citation": 'L. Liu, D. Dugas, G. Cesari, R. Siegwart, and R. Dubé, "Robot navigation in crowded environments using deep reinforcement learning," in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2020, pp. 5671–5677, doi: 10.1109/IROS45743.2020.9341540.',
        "Title": "Robot navigation in crowded environments using deep reinforcement learning",
        "Authors": "Lining Liu, Daniel Dugas, Gabriel Cesari, Roland Siegwart, Renaud Dubé",
        "Year": "2020",
        "Venue": "Proc. IEEE/RSJ IROS, pp. 5671–5677",
        "Publication Type": "Conference paper",
        "DOI / Official URL": "10.1109/IROS45743.2020.9341540",
        "Publisher Verification Source": "IEEE Xplore (doi.org/10.1109/IROS45743.2020.9341540)",
        "In-text Location": "§2.5",
        "Claim Supported?": "Yes (crowded-environment navigation with limited FOV sensing via deep RL)",
        "Action Taken": "Corrected unmatched citation to IROS 2020; pages 5671–5677 and DOI verified",
        "Verification Status": "VERIFIED"
    }
]

headers = [
    "Ref No.",
    "Final IEEE Citation",
    "Title",
    "Authors",
    "Year",
    "Venue",
    "Publication Type",
    "DOI / Official URL",
    "Publisher Verification Source",
    "In-text Location",
    "Claim Supported?",
    "Action Taken",
    "Verification Status"
]

def export_csv(filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for r in records:
            writer.writerow(r)
    print(f"Exported CSV: {filename}")

def export_xlsx(filename):
    rows = []
    for r in records:
        rows.append([str(r.get(h, '')) for h in headers])

    strings = []
    string_map = {}

    def get_str_idx(s):
        if s not in string_map:
            string_map[s] = len(strings)
            strings.append(s)
        return string_map[s]

    for h in headers:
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
    h_cells = "".join(f'<c r="{col_name(c+1)}1" t="s" s="1"><v>{get_str_idx(h)}</v></c>' for c, h in enumerate(headers))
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
    print(f"Generated XLSX: {filename}")

export_csv("/home/faiza/Punjabi_HARP/REFERENCE_AUDIT.csv")
export_xlsx("/home/faiza/Punjabi_HARP/REFERENCE_AUDIT.xlsx")
