import zipfile
import xml.sax.saxutils as saxutils
import os

def create_docx(filename):
    # Paragraphs and text definitions
    doc_xml_parts = []
    
    def p(text, bold=False, italic=False, size=23, space_after=120, align='both', heading=None):
        b_tag = "<w:b/>" if bold else ""
        i_tag = "<w:i/>" if italic else ""
        jc_tag = f'<w:jc w:val="{align}"/>' if align else ""
        spacing_tag = f'<w:spacing w:after="{space_after}" w:line="276" w:lineRule="auto"/>'
        
        # Heading styles or standard
        r_pr = f'<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>{b_tag}{i_tag}<w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr>'
        
        p_xml = f'''<w:p>
          <w:pPr>
            {jc_tag}
            {spacing_tag}
          </w:pPr>
          <w:r>
            {r_pr}
            <w:t xml:space="preserve">{saxutils.escape(text)}</w:t>
          </w:r>
        </w:p>'''
        return p_xml

    def p_styled(runs, space_after=120, align='both', indent_left=0, indent_hanging=0):
        jc_tag = f'<w:jc w:val="{align}"/>' if align else ""
        ind_tag = f'<w:ind w:left="{indent_left}" w:hanging="{indent_hanging}"/>' if indent_left or indent_hanging else ""
        spacing_tag = f'<w:spacing w:after="{space_after}" w:line="276" w:lineRule="auto"/>'
        
        runs_xml = []
        for r_text, r_bold, r_italic, r_size in runs:
            b_tag = "<w:b/>" if r_bold else ""
            i_tag = "<w:i/>" if r_italic else ""
            r_pr = f'<w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>{b_tag}{i_tag}<w:sz w:val="{r_size}"/><w:szCs w:val="{r_size}"/></w:rPr>'
            runs_xml.append(f'''<w:r>
              {r_pr}
              <w:t xml:space="preserve">{saxutils.escape(r_text)}</w:t>
            </w:r>''')
            
        return f'''<w:p>
          <w:pPr>
            {jc_tag}
            {ind_tag}
            {spacing_tag}
          </w:pPr>
          {''.join(runs_xml)}
        </w:p>'''

    def make_table(headers, rows, col_widths):
        # col_widths in twips (total available page width ~ 9360 twips for 1 inch margin on A4)
        tbl_pr = '''<w:tblPr>
          <w:tblW w:w="9360" w:type="dxa"/>
          <w:tblBorders>
            <w:top w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
            <w:left w:val="none"/>
            <w:bottom w:val="single" w:sz="4" w:space="0" w:color="CCCCCC"/>
            <w:right w:val="none"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="E0E0E0"/>
            <w:insideV w:val="none"/>
          </w:tblBorders>
          <w:tblCellMar>
            <w:top w:w="100" w:type="dxa"/>
            <w:left w:w="120" w:type="dxa"/>
            <w:bottom w:w="100" w:type="dxa"/>
            <w:right w:w="120" w:type="dxa"/>
          </w:tblCellMar>
        </w:tblPr>'''
        
        tbl_grid = '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{w}"/>' for w in col_widths) + '</w:tblGrid>'
        
        # Header row
        h_cells = []
        for i, h in enumerate(headers):
            h_cells.append(f'''<w:tc>
              <w:tcPr>
                <w:tcW w:w="{col_widths[i]}" w:type="dxa"/>
                <w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>
              </w:tcPr>
              {p(h, bold=True, size=21, space_after=60, align='left')}
            </w:tc>''')
        h_row = f'<w:tr><w:trPr><w:tblHeader/></w:trPr>{"".join(h_cells)}</w:tr>'
        
        # Body rows
        b_rows = []
        for row in rows:
            r_cells = []
            for i, val in enumerate(row):
                r_cells.append(f'''<w:tc>
                  <w:tcPr>
                    <w:tcW w:w="{col_widths[i]}" w:type="dxa"/>
                  </w:tcPr>
                  {p(val, bold=False, size=20, space_after=40, align='left')}
                </w:tc>''')
            b_rows.append(f'<w:tr>{"".join(r_cells)}</w:tr>')
            
        return f'<w:tbl>{tbl_pr}{tbl_grid}{h_row}{"".join(b_rows)}</w:tbl>'

    # Assemble Document XML
    body = []
    
    # Title
    body.append(p("CHAPTER 2: LITERATURE REVIEW", bold=True, size=28, space_after=200, align='left'))
    
    # Intro
    body.append(p("This chapter reviews local-navigation methods for a differential-drive robot operating around pedestrians. For each method family it records what the method does, why researchers use it, its strengths and limitations, and whether the evidence justifies the added complexity over a tuned conventional ROS 2 stack [1], [2]. The review motivates a baseline-first study in which the final architecture is selected from measured evidence rather than assumed.", size=23, space_after=140))
    
    # 2.1
    body.append(p("2.1 Reactive and Geometric Local Navigation", bold=True, size=25, space_after=120, align='left'))
    body.append(p("A local planner must choose velocity commands that respect the robot’s kinematic limits while obstacles move. The Dynamic Window Approach (DWA) searches the velocities reachable within one control interval and scores them by progress, clearance and speed [3]; the DWB controller in Nav2 is a configurable ROS 2 descendant of this idea [2], [4]. Velocity obstacles (VO) identify velocities that lead to collision with a moving obstacle if it keeps its current velocity [5]; reciprocal velocity obstacles (RVO) and ORCA let agents that follow the same rule share the avoidance effort [6], [7]. Timed Elastic Band (TEB) optimises a timed trajectory under kinematic and clearance constraints [8]. These planners are cheap, interpretable and already available in ROS 2 [4], which is why they are the natural baseline. Their limitation around people is that constant-velocity and reciprocity assumptions break down when pedestrians do not cooperate or change course, and purely reactive evaluation can produce hesitation or freezing in interacting crowds [9]. For HARP these methods define Pipeline A. They justify no additional machinery unless measured failures (late avoidance, oscillation, deadlock, small clearances) are actually observed.", size=23, space_after=140))
    
    # 2.2
    body.append(p("2.2 Sampling-Based Predictive Control", bold=True, size=25, space_after=120, align='left'))
    body.append(p("Model predictive control optimises behaviour over a finite horizon. Model predictive path integral (MPPI) control, derived in the information-theoretic framework of Williams et al., samples control sequences and weights them by trajectory cost, so non-smooth costs such as personal-space penalties can be used without gradients [10]. Global-path guidance and integration with task and path planning have been demonstrated on ground vehicles [11], [12], and an MPPI controller is available in Nav2 [2]. Its strengths are flexible cost design and parallel evaluation; its limitations are sampling noise, sensitivity to horizon and temperature settings, and compute load. MPPI rolls out the robot’s own motion; it does not forecast pedestrians unless it is given predicted costs. A switch from DWB to MPPI can therefore change performance independently of any human-awareness. This is why the study isolates the controller with an MPPI-only ablation before attributing gains to human costs (Section 2.7).", size=23, space_after=140))
    
    # 2.3
    body.append(p("2.3 Pedestrian Motion Models and Forecasting", bold=True, size=25, space_after=120, align='left'))
    body.append(p("The social force model describes pedestrians as agents driven toward goals and repelled by others [13], and it remains a compact physical prior. Deep forecasters learn interactions from data: Social LSTM pools neighbouring hidden states [14], Social GAN generates multiple socially plausible futures [15], Social-STGCNN models interactions as a spatio-temporal graph [16], AgentFormer applies agent-aware transformers [17], and PECNet and Y-net condition predictions on goals [18], [19]. Trajectron++ adds dynamic feasibility and heterogeneous inputs [20]. Recent work extends this with graph–attention–generative models, environment encoders and dynamic-intention modelling [21], [22], [23], and first-person-view prediction relevant to onboard sensing [24]; a survey organises the field [25]. These models are strong on benchmark datasets, but benchmarks score displacement error offline, and even forecast evaluation conventions are contested: scoring each agent independently can hide inconsistencies between agents’ futures [26]. Forecast accuracy is therefore not evidence of navigation safety. Integrating prediction into control has been reported with hybrid sensing [27] and with learned predictors inside MPC on a physical robot, where open-loop prediction gains did not map directly onto closed-loop behaviour and a constant-velocity predictor served as the comparison [28]. For HARP this implies that short-horizon prediction (Pipeline C) is a hypothesis to test against a constant-velocity predictor and against no prediction, not an assumed improvement.", size=23, space_after=140))
    
    # 2.4
    body.append(p("2.4 Socially Aware Navigation: Surveys, Planners and Evaluation", bold=True, size=25, space_after=120, align='left'))
    body.append(p("Human-aware navigation extends collision avoidance with comfort, naturalness and sociability [29], and later surveys organise the open problems and taxonomy [30], [31], including how human requirements connect to planning and evaluation [32]. Representative planners add psychological and social constraints [33], uncertainty-based objectives and constraints with real-robot validation [34], future-aware learned policies [35] and multi-modal pedestrian-aware frameworks for sidewalk delivery [36]. These support adding human-aware costs but do not show that every platform needs explicit prediction. On evaluation, guideline papers argue for principled, comparable protocols and human-centred measures beyond path length and success rate [37], [38], [39]. Datasets and simulators standardise pedestrian interaction and scenario geometry [40], [41], [42], and reviews of learning-based methods and benchmarking practice report that results are obtained on differing platforms, metrics and conditions [43], [44]. The latter, an arXiv preprint, notes that the community has not agreed on how social navigation should be benchmarked [44]. This justifies matched-scenario, multi-metric evaluation on the target platform.", size=23, space_after=140))
    
    # 2.5
    body.append(p("2.5 Learning-Based Crowd Navigation", bold=True, size=25, space_after=120, align='left'))
    body.append(p("Deep reinforcement learning has been applied to socially aware motion planning [45], attention-based crowd–robot interaction [46], planning among decision-making agents [47], and crowded-environment navigation with limited-field-of-view sensing [48]. These policies can express behaviours that are hard to encode as geometric rules. Their drawbacks for a short-duration undergraduate study are dependence on training distributions and reward design, difficulty certifying rare-event safety, reproducibility, and training cost. Learned components are therefore treated as candidate modules for Pipeline C (for example a forecaster) rather than as end-to-end motor policies.", size=23, space_after=140))
    
    # Table 2.1
    body.append(p("Table 2.1: Method families and their implications for HARP", bold=True, size=22, space_after=80, align='left'))
    t1_headers = ["Family", "Strength", "Main limitation", "Role in HARP study"]
    t1_rows = [
        ["Reactive geometric (DWA/DWB, VO/ORCA, TEB)", "Cheap, interpretable, supported in ROS 2", "Assumes cooperative or constant-velocity agents; hesitation or oscillation near people", "Pipeline A baseline; must be tuned and characterised first"],
        ["Sampling MPC (MPPI)", "Flexible non-smooth costs; parallel rollouts", "Sampling noise, tuning, compute; no pedestrian forecast by itself", "Controller in B; MPPI-only ablation isolates controller effect"],
        ["Human-aware costs (personal space, direction)", "Encodes comfort and legibility with current state", "Needs reliable tracking; risk of excess caution", "Intervention in B (B1)"],
        ["Trajectory prediction", "Anticipates crossings; multimodal, uncertainty-aware", "Offline metrics ≠ navigation safety; latency, timestamp and occlusion errors", "Conditional intervention in C, vs. constant-velocity and no prediction"],
        ["End-to-end learned policies", "Can capture implicit social behaviour", "Training data, safety assurance, reproducibility", "Out of scope; context only"]
    ]
    body.append(make_table(t1_headers, t1_rows, [2200, 2200, 2560, 2400]))
    body.append(p("", size=10, space_after=140))
    
    # 2.6
    body.append(p("2.6 Synthesis and Research Gap", bold=True, size=25, space_after=120, align='left'))
    body.append(p("The literature offers mature geometric planners, sampling-based predictive controllers, human-aware objectives and learned forecasters, but each is reported on different robots, sensors, scenarios and metrics [44], [37]. It would be too strong to claim that the field lacks controlled comparisons. The gap that matters for this thesis is specific: HARP does not yet have a systematically characterized dynamic-navigation baseline in pedestrian environments. Adding sophisticated human prediction before establishing whether the baseline actually fails, where it fails and why would introduce complexity without evidence. The study therefore establishes the baseline first and then evaluates human awareness and prediction as targeted interventions.", size=23, space_after=140))
    
    body.append(p_styled([
        ("RQ1: ", True, False, 23),
        ("What are the safety, reliability and efficiency limitations of a tuned conventional ROS 2 navigation baseline in controlled pedestrian scenarios? ", False, False, 23),
        ("RQ2: ", True, False, 23),
        ("Which of those measured limitations, if any, are reduced by adding pedestrian tracking and socially aware local planning? ", False, False, 23),
        ("RQ3: ", True, False, 23),
        ("Does short-horizon pedestrian-motion prediction provide enough additional benefit over human-aware planning to justify its computational and integration complexity?", False, False, 23)
    ], space_after=140))
    
    # 2.7
    body.append(p("2.7 Experimental Pipelines", bold=True, size=25, space_after=120, align='left'))
    body.append(p("The three pipelines are a deliberate scientific comparison, not a ladder toward an assumed best system. All share the differential-drive base, odometry, localization, global planner, geometric costmaps, an independent collision monitor and matched speed and acceleration limits. Pipeline A: LiDAR + odometry → SLAM/localization → geometric costmaps → Nav2 global planner → tuned DWB → collision monitor → actuation. Pipeline B keeps this backbone, replaces DWB with MPPI and adds pedestrian detection/tracking with human-aware costs; it is run as B0 (MPPI only, no human layer) and B1 (MPPI with human awareness), so B1 versus B0 isolates human awareness and B0 versus A isolates the controller. Pipeline C adds short-horizon forecasts to B1 and is run with a constant-velocity forecaster (C0) and a learned forecaster drawn from Section 2.3 (C1), so C0 versus B1 isolates forecasting itself and C1 versus C0 isolates learned prediction. Pipeline C is evaluated only to determine whether prediction produces measurable improvement beyond current-state human awareness.", size=23, space_after=140))
    
    # Table 2.2
    body.append(p("Table 2.2: Design of the three experimental pipelines", bold=True, size=22, space_after=80, align='left'))
    t2_headers = ["Feature", "Pipeline A: characterized reactive baseline", "Pipeline B: human-awareness intervention", "Pipeline C: conditional prediction intervention"]
    t2_rows = [
        ["Architectural role", "Tuned DWB on geometric costmaps; reference system", "A plus MPPI, tracking and human-aware costs; variants B0, B1", "B1 plus short-horizon forecasts and uncertainty-aware time-varying costs; variants C0, C1"],
        ["Question answered", "RQ1", "RQ2 (B1 vs. B0 and A)", "RQ3 (C vs. B1)"],
        ["Why included", "Gains of later stages are meaningless without a measured reference", "Tests whether representing people explicitly fixes baseline failures; B0 prevents confusing controller and awareness effects", "Tests whether anticipation helps beyond current-state awareness; included only if residual failures warrant it"],
        ["Failure mode tested", "Late reaction to crossing and head-on walkers, oscillation, corridor or doorway deadlock, small clearances", "Reduced clearance, personal-space intrusion and hesitation caused by treating people as static obstacles", "Residual late braking, crossing conflicts, stop-and-go motion"],
        ["Main risks", "Under-tuned baseline inflating later gains; TF or costmap instability; delayed reaction", "Track loss, false detections, excessive caution, MPPI sampling noise, compute load", "Forecast error, timestamp mismatch, latency, over-wide uncertainty margins"],
        ["Safety fallback", "Bounded speeds, verified TF timing, progress checks, independent collision monitor", "Confidence gating, track timeouts, geometric-cost fallback, bounded cost weights, collision monitor", "Reject stale or low-confidence forecasts, inflate margins, revert to B1 costs, collision monitor stays active"],
        ["Evidence to progress", "Failure modes are repeatable and quantified after tuning is frozen", "B1 improves targeted failure metrics over B0 and A beyond a predeclared margin; residual failures look anticipation-related", "Selected only if gain over B1 exceeds the predeclared margin within the latency budget"],
        ["Evidence that more complexity is unnecessary", "A meets predeclared safety and efficiency thresholds: stop and adopt A", "B1 meets thresholds, or residual failures are not predictable: stop at B1", "C0 and C1 show no measurable gain over B1, or violate the latency budget: retain B1 (or A)"]
    ]
    body.append(make_table(t2_headers, t2_rows, [1800, 2400, 2560, 2600]))
    body.append(p("", size=10, space_after=140))
    
    # 2.8
    body.append(p("2.8 Evaluation Plan", bold=True, size=25, space_after=120, align='left'))
    body.append(p("The plan fits about three months. Weeks 1–2: simulation and physical bring-up of Pipeline A, odometry/TF/sensor checks, logging and emergency-stop validation. Weeks 3–4: tune and freeze Pipeline A, run pilot scenarios, identify repeatable failure modes. Weeks 5–6: implement Pipeline B, run the MPPI-only and human-aware ablations. Weeks 7–8: decide from the pilot data whether prediction is justified, and implement Pipeline C only as a bounded extension. Weeks 9–12: freeze all architectures, collect data, analyse failures, run statistics and write up. Development uses a laptop; migration to Jetson/Raspberry Pi hardware is future work, so compute figures are reported as measured on the test machine.", size=23, space_after=140))
    
    body.append(p_styled([
        ("Controlled variables. ", True, False, 23),
        ("Robot speed and acceleration limits, start and goal poses, pedestrian paths, corridor width, obstacle placement, sensor mounting, lighting, map, localization method, global planner and safety monitor remain constant across pipelines. Scenarios (crossing, head-on, corridor and doorway encounters) are first run with repeatable simulated actors, then as supervised physical trials with pacing cues for the pedestrian.", False, False, 23)
    ], space_after=140))
    
    body.append(p_styled([
        ("Metrics. ", True, False, 23),
        ("Task success rate; collisions; near-collisions; minimum human clearance; personal-space violations; oscillation and deadlock frequency; path length; traversal time; control-loop rate; perception-to-control latency; and CPU/GPU load where relevant. Safety thresholds and the margins in Table 2.2 are declared before confirmatory data collection, following guidance on principled and comparable social-navigation evaluation [37], [39].", False, False, 23)
    ], space_after=140))
    
    body.append(p_styled([
        ("Statistics. ", True, False, 23),
        ("At least 10 pilot trials are run per scenario per variant; pilot variance sets the number of confirmatory repetitions. Because scenarios are matched across variants, paired or repeated-measures analyses are used: paired tests for continuous outcomes, exact paired tests for binary outcomes, and non-parametric alternatives (for example Wilcoxon signed-rank) when assumptions are violated. Effect sizes and confidence intervals are reported with p-values, multiple comparisons are corrected, and non-significance is never treated as proof of equivalence; equivalence claims require a predeclared margin and a corresponding test.", False, False, 23)
    ], space_after=140))
    
    # 2.9
    body.append(p("2.9 Summary", bold=True, size=25, space_after=120, align='left'))
    body.append(p("The reviewed work shows capable reactive, predictive and learned approaches but gives no basis for assuming that HARP needs the most complex one. The contribution of this thesis is a controlled, matched-scenario comparison that characterizes the conventional baseline first, tests human awareness separately from the controller change, and tests prediction only where residual failures warrant it. The final architecture is whichever is the least complex pipeline that meets the predeclared safety and performance criteria.", size=23, space_after=160))
    
    # REFERENCES
    body.append(p("REFERENCES", bold=True, size=25, space_after=140, align='left'))
    
    ref_list = [
        '[1] S. Macenski, T. Foote, B. Gerkey, C. Lalancette, and W. Woodall, “Robot Operating System 2: Design, architecture, and uses in the wild,” Sci. Robot., vol. 7, no. 66, Art. no. eabm6074, 2022, doi: 10.1126/scirobotics.abm6074.',
        '[2] S. Macenski, F. Martín, R. White, and J. Ginés Clavero, “The Marathon 2: A navigation system,” in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2020, pp. 2718–2725, doi: 10.1109/IROS45743.2020.9341207.',
        '[3] D. Fox, W. Burgard, and S. Thrun, “The dynamic window approach to collision avoidance,” IEEE Robot. Autom. Mag., vol. 4, no. 1, pp. 23–33, Mar. 1997, doi: 10.1109/100.580977.',
        '[4] S. Macenski, T. Moore, D. V. Lu, A. Merzlyakov, and M. Ferguson, “From the desks of ROS maintainers: A survey of modern & capable mobile robotics algorithms in the ROS 2 ecosystem,” Robot. Auton. Syst., vol. 168, Art. no. 104493, 2023, doi: 10.1016/j.robot.2023.104493.',
        '[5] P. Fiorini and Z. Shiller, “Motion planning in dynamic environments using velocity obstacles,” Int. J. Robot. Res., vol. 17, no. 7, pp. 760–772, Jul. 1998, doi: 10.1177/027836499801700706.',
        '[6] J. van den Berg, M. Lin, and D. Manocha, “Reciprocal velocity obstacles for real-time multi-agent navigation,” in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2008, pp. 1928–1935, doi: 10.1109/ROBOT.2008.4543489.',
        '[7] J. van den Berg, S. J. Guy, M. Lin, and D. Manocha, “Reciprocal n-body collision avoidance,” in Robotics Research, ser. Springer Tracts Adv. Robot., vol. 70. Berlin, Germany: Springer, 2011, pp. 3–19, doi: 10.1007/978-3-642-19457-3_1.',
        '[8] C. Rösmann, W. Feiten, T. Wösch, F. Hoffmann, and T. Bertram, “Efficient trajectory optimization using a sparse model,” in Proc. Eur. Conf. Mobile Robots (ECMR), 2013, pp. 138–143, doi: 10.1109/ECMR.2013.6698833.',
        '[9] P. Trautman and A. Krause, “Unfreezing the robot: Navigation in dense, interacting crowds,” in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2010, pp. 797–803, doi: 10.1109/IROS.2010.5654369.',
        '[10] G. Williams, P. Drews, B. Goldfain, J. M. Rehg, and E. A. Theodorou, “Information-theoretic model predictive control: Theory and applications to autonomous driving,” IEEE Trans. Robot., vol. 34, no. 6, pp. 1603–1622, Dec. 2018, doi: 10.1109/TRO.2018.2865891.',
        '[11] D.-H. Nam and H.-G. Kim, “MPPI-based integrated task assignment, path planning, and control for unmanned ground vehicles,” Int. J. Control Autom. Syst., vol. 22, no. 12, pp. 3641–3652, Dec. 2024, doi: 10.1007/s12555-024-0543-7.',
        '[12] J. Li, A. Wang, Y. Lyu, and Z. Ding, “Global path guided model predictive path integral control: Applications to GPU-parallelizable robot simulation systems,” Comput. Electr. Eng., vol. 120, Art. no. 109645, Dec. 2024, doi: 10.1016/j.compeleceng.2024.109645.',
        '[13] D. Helbing and P. Molnár, “Social force model for pedestrian dynamics,” Phys. Rev. E, vol. 51, no. 5, pp. 4282–4286, May 1995, doi: 10.1103/PhysRevE.51.4282.',
        '[14] A. Alahi, K. Goel, V. Ramanathan, A. Robicquet, L. Fei-Fei, and S. Savarese, “Social LSTM: Human trajectory prediction in crowded spaces,” in Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR), 2016, pp. 961–971, doi: 10.1109/CVPR.2016.110.',
        '[15] A. Gupta, J. Johnson, L. Fei-Fei, S. Savarese, and A. Alahi, “Social GAN: Socially acceptable trajectories with generative adversarial networks,” in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 2255–2264, doi: 10.1109/CVPR.2018.00240.',
        '[16] A. Mohamed, K. Qian, M. Elhoseiny, and C. Claudel, “Social-STGCNN: A social spatio-temporal graph convolutional neural network for human trajectory prediction,” in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2020, pp. 14424–14432, doi: 10.1109/CVPR42600.2020.01443.',
        '[17] Y. Yuan, X. Weng, Y. Ou, and K. M. Kitani, “AgentFormer: Agent-aware transformers for socio-temporal multi-agent forecasting,” in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2021, pp. 9813–9823, doi: 10.1109/ICCV48922.2021.00967.',
        '[18] K. Mangalam, H. Girase, S. Agarwal, K.-H. Lee, E. Adeli, J. Malik, and A. Gaidon, “It is not the journey but the destination: Endpoint conditioned trajectory prediction,” in Computer Vision – ECCV 2020, ser. Lecture Notes Comput. Sci., vol. 12348. Cham, Switzerland: Springer, 2020, pp. 759–776, doi: 10.1007/978-3-030-58536-5_45.',
        '[19] K. Mangalam, Y. An, H. Girase, and J. Malik, “From goals, waypoints & paths to long term human trajectory forecasting,” in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2021, pp. 15233–15242, doi: 10.1109/ICCV48922.2021.01495.',
        '[20] T. Salzmann, B. Ivanovic, P. Chakravarty, and M. Pavone, “Trajectron++: Dynamically-feasible trajectory forecasting with heterogeneous data,” in Computer Vision – ECCV 2020, ser. Lecture Notes Comput. Sci., vol. 12363. Cham, Switzerland: Springer, 2020, pp. 683–700, doi: 10.1007/978-3-030-58523-5_40.',
        '[21] M. H. Kaka Khel, P. Greaney, M. McAfee, S. Moffett, and K. Meehan, “GSTGM: Graph, spatial–temporal attention and generative based model for pedestrian multi-path prediction,” Image Vis. Comput., vol. 151, Art. no. 105245, Nov. 2024, doi: 10.1016/j.imavis.2024.105245.',
        '[22] Y. Su, Y. Li, W. Wang, J. Zhou, and X. Li, “A unified environmental network for pedestrian trajectory prediction,” in Proc. AAAI Conf. Artif. Intell., vol. 38, no. 5, 2024, pp. 4970–4978, doi: 10.1609/aaai.v38i5.28301.',
        '[23] S. Liu, J. Sun, P. Yao, Y. Zhu, T. Mao, and Z. Wang, “DTDNet: Dynamic target driven network for pedestrian trajectory prediction,” Front. Neurosci., vol. 18, Art. no. 1346374, 2024, doi: 10.3389/fnins.2024.1346374.',
        '[24] T. Yagi, K. Mangalam, R. Yonetani, and Y. Sato, “Future person localization in first-person videos,” in Proc. IEEE/CVF Conf. Comput. Vis. Pattern Recognit. (CVPR), 2018, pp. 7593–7602, doi: 10.1109/CVPR.2018.00792.',
        '[25] P. Kothari, S. Kreiss, and A. Alahi, “Human trajectory forecasting in crowds: A deep learning perspective,” IEEE Trans. Intell. Transp. Syst., vol. 23, no. 7, pp. 7386–7400, Jul. 2022, doi: 10.1109/TITS.2021.3069362.',
        '[26] E. Weng, H. Hoshino, D. Ramanan, and K. Kitani, “Joint metrics matter: A better standard for trajectory forecasting,” in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), 2023, pp. 20315–20326, doi: 10.1109/ICCV51070.2023.01858.',
        '[27] H.-Y. Chen, P.-H. Huang, and L.-C. Fu, “Social crowd navigation of a mobile robot based on human trajectory prediction and hybrid sensing,” Auton. Robots, vol. 47, no. 4, pp. 339–351, 2023, doi: 10.1007/s10514-023-10103-x.',
        '[28] M. P. Aslam, B. Derajic, M.-K. Bouzidi, S. Bernhard, and J. O. Ringert, “Model predictive control for crowd navigation via learning-based trajectory prediction,” in Proc. 22nd Int. Conf. Informatics Control, Autom. Robot. (ICINCO), vol. 2, SciTePress, 2025, pp. 251–258, doi: 10.5220/0013710400003843.',
        '[29] T. Kruse, A. K. Pandey, R. Alami, and A. Kirsch, “Human-aware robot navigation: A survey,” Robot. Auton. Syst., vol. 61, no. 12, pp. 1726–1743, Dec. 2013, doi: 10.1016/j.robot.2013.05.007.',
        '[30] C. Mavrogiannis, F. Baldini, A. Wang, D. Zhao, P. Trautman, A. Steinfeld, and J. Oh, “Core challenges of social robot navigation: A survey,” ACM Trans. Hum.-Robot Interact., vol. 12, no. 3, Art. no. 36, 2023, doi: 10.1145/3583741.',
        '[31] P. T. Singamaneni, P. Bachiller-Burgos, L. J. Manso, A. Garrell, A. Sanfeliu, A. Spalanzani, and R. Alami, “A survey on socially aware robot navigation: Taxonomy and future challenges,” Int. J. Robot. Res., vol. 43, no. 10, pp. 1533–1572, 2024, doi: 10.1177/02783649241230562.',
        '[32] J. Karwowski, W. Szynkiewicz, and E. Niewiadomska-Szynkiewicz, “Bridging requirements, planning, and evaluation: A review of social robot navigation,” Sensors, vol. 24, no. 9, Art. no. 2794, 2024, doi: 10.3390/s24092794.',
        '[33] A. Bera, T. Randhavane, R. Prinja, and D. Manocha, “SocioSense: Robot navigation amongst pedestrians with social and psychological constraints,” in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2017, pp. 7018–7025, doi: 10.1109/IROS.2017.8206628.',
        '[34] T. Akhtyamov, A. Kashirin, A. Postnikov, I. Sosin, and G. Ferrer, “Social robot navigation through constrained optimization: A comprehensive study of uncertainty-based objectives and constraints in the simulated and real world,” Robot. Auton. Syst., vol. 183, Art. no. 104830, 2025, doi: 10.1016/j.robot.2024.104830.',
        '[35] Z. Gong, T. Hu, R. Qiu, and J. Liang, “From cognition to precognition: A future-aware framework for social navigation,” in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2025, doi: 10.1109/ICRA55743.2025.11127910.',
        '[36] Y. Zhou, M. Wen, X. Chen, C. Zhao, J. Guo, Jun Zhang, Y. Yue, and Y. Ma, “Towards safe and efficient last-mile delivery: A multi-modal socially aware navigation framework for autonomous robots on pedestrian-crowded sidewalks,” in Proc. IEEE Int. Conf. Cybern. Intell. Syst. (CIS) and IEEE Int. Conf. Robot. Autom. Mechatronics (RAM), 2024, pp. 392–398, doi: 10.1109/CIS-RAM61939.2024.10672669.',
        '[37] A. Francis et al., “Principles and guidelines for evaluating social robot navigation algorithms,” ACM Trans. Hum.-Robot Interact., vol. 14, no. 2, Art. no. 34, 2025, doi: 10.1145/3700599.',
        '[38] I. Okunevich, V. Hilaire, S. Galland, O. Lamotte, L. Shilova, Y. Ruichek, and Z. Yan, “Human-centered benchmarking for socially-compliant robot navigation,” in Proc. Eur. Conf. Mobile Robots (ECMR), 2023, doi: 10.1109/ECMR59166.2023.10256378.',
        '[39] Y. Gao and C.-M. Huang, “Evaluation of socially-aware robot navigation,” Front. Robot. AI, vol. 8, Art. no. 721317, 2022, doi: 10.3389/frobt.2021.721317.',
        '[40] J. W. Bae et al., “SiT dataset: Socially interactive pedestrian trajectory dataset for social navigation robots,” in Advances in Neural Information Processing Systems (NeurIPS), vol. 36, 2023, doi: 10.52202/075280-1067.',
        '[41] A. Biswas, A. Wang, G. Silvera, A. Steinfeld, and H. Admoni, “SocNavBench: A grounded simulation testing framework for evaluating social navigation,” ACM Trans. Hum.-Robot Interact., vol. 11, no. 3, Art. no. 26, 2022, doi: 10.1145/3476413.',
        '[42] R. Chandra, Z. Sprague, and J. Biswas, “SOCIALGYM 2.0: Simulator for multi-robot learning and navigation in shared human spaces,” in Proc. AAAI Conf. Artif. Intell., vol. 38, no. 21, 2024, pp. 23778–23780, doi: 10.1609/aaai.v38i21.30562.',
        '[43] R. Alyassi, C. Cadena, R. Riener, and D. Paez-Granados, “Social robot navigation: A review and benchmarking of learning-based methods,” Front. Robot. AI, vol. 12, Art. no. 1658643, 2025, doi: 10.3389/frobt.2025.1658643.',
        '[44] P. Chhetri, A. Torrejón, S. Eslava, and L. J. Manso, “A short methodological review on social robot navigation benchmarking,” arXiv:2510.22448, 2025.',
        '[45] Y. F. Chen, M. Everett, M. Liu, and J. P. How, “Socially aware motion planning with deep reinforcement learning,” in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2017, pp. 1343–1350, doi: 10.1109/IROS.2017.8202312.',
        '[46] C. Chen, Y. Liu, S. Kreiss, and A. Alahi, “Crowd-robot interaction: Crowd-aware robot navigation with attention-based deep reinforcement learning,” in Proc. IEEE Int. Conf. Robot. Autom. (ICRA), 2019, pp. 6015–6022, doi: 10.1109/ICRA.2019.8794134.',
        '[47] M. Everett, Y. F. Chen, and J. P. How, “Motion planning among dynamic, decision-making agents with deep reinforcement learning,” in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2018, pp. 3052–3059, doi: 10.1109/IROS.2018.8593871.',
        '[48] L. Liu, D. Dugas, G. Cesari, R. Siegwart, and R. Dubé, “Robot navigation in crowded environments using deep reinforcement learning,” in Proc. IEEE/RSJ Int. Conf. Intell. Robots Syst. (IROS), 2020, pp. 5671–5677, doi: 10.1109/IROS45743.2020.9341540.'
    ]
    
    for ref in ref_list:
        body.append(p_styled([(ref, False, False, 21)], space_after=60, align='both', indent_left=360, indent_hanging=360))
        
    # Section properties (Page size: A4, Margins: 1 inch = 1440 twips)
    sect_pr = '''<w:sectPr>
      <w:pgSz w:w="11906" w:h="16838"/>
      <w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="720" w:footer="720" w:gutter="0"/>
      <w:cols w:space="720"/>
      <w:docGrid w:linePitch="360"/>
    </w:sectPr>'''
    
    document_xml = f'''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"
            xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <w:body>
    {''.join(body)}
    {sect_pr}
  </w:body>
</w:document>'''

    content_types_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
</Types>'''

    rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>'''

    doc_rels_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>'''

    styles_xml = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman"/>
        <w:sz w:val="23"/>
        <w:szCs w:val="23"/>
        <w:lang w:val="en-US"/>
      </w:rPr>
    </w:rPrDefault>
    <w:pPrDefault>
      <w:pPr>
        <w:spacing w:line="276" w:lineRule="auto" w:after="120"/>
      </w:pPr>
    </w:pPrDefault>
  </w:docDefaults>
</w:styles>'''

    with zipfile.ZipFile(filename, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', content_types_xml)
        z.writestr('_rels/.rels', rels_xml)
        z.writestr('word/_rels/document.xml.rels', doc_rels_xml)
        z.writestr('word/document.xml', document_xml)
        z.writestr('word/styles.xml', styles_xml)
    print(f"Generated DOCX: {filename}")

create_docx("/home/faiza/Punjabi_HARP/FINAL_CHAPTER_2.docx")
