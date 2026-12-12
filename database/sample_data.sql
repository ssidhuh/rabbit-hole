-- Rabbit Hole sample data (PostgreSQL)
-- Exported 2026-12-12 from the live database.
-- Contains shared content only: topics, topic connections, articles and
-- research sources. No user accounts or personal data are included.
--
-- Load after schema.sql:
--   psql -d rabbit_hole -f database/schema.sql
--   psql -d rabbit_hole -f database/sample_data.sql

BEGIN;

-- topics: 4 rows
INSERT INTO topics ("id", "slug", "title", "category", "summary", "description", "source", "created_at") VALUES (1, 'artificial-intelligence', 'Artificial Intelligence', 'Technology', 'The project of building machines that perform tasks we associate with intelligence — reasoning, perceiving, learning, and deciding.', 'Explore how machines learn, recognise patterns, and solve complex problems.', 'Encyclopaedia Britannica', '2026-12-04 11:41:08.709837'::timestamp);
INSERT INTO topics ("id", "slug", "title", "category", "summary", "description", "source", "created_at") VALUES (2, 'machine-learning', 'Machine Learning', 'Technology', 'A family of methods that improve at a task by extracting patterns from examples rather than following hand-written instructions.', 'Explore the methods that allow computers to learn patterns from data.', 'Wikipedia', '2026-12-04 12:09:11.295327'::timestamp);
INSERT INTO topics ("id", "slug", "title", "category", "summary", "description", "source", "created_at") VALUES (3, 'ancient-rome', 'Ancient Rome', 'History', 'Discover the civilisation, engineering, culture, and events that shaped the Roman Empire.', 'Explore the Roman world, its engineering, culture, and legacy.', 'Encyclopaedia Britannica', '2026-12-04 15:53:51.443559'::timestamp);
INSERT INTO topics ("id", "slug", "title", "category", "summary", "description", "source", "created_at") VALUES (4, 'black-holes', 'Black Holes', 'Science', 'Regions where gravity has won completely. Stellar remnants, galactic monsters, and the information paradox.', 'Explore regions of space where gravity is so strong that even light cannot escape.', 'NASA Science', '2026-12-07 08:36:51.633249'::timestamp);
SELECT setval(pg_get_serial_sequence('topics', 'id'), (SELECT MAX(id) FROM topics));

-- topic_connections: 0 rows

-- research_sources: 54 rows
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (1, 'What is AI? All you wanted to know but were afraid to ask', 'https://blog.richardvanhooijdonk.com/en/everything-you-always-wanted-to-know-about-artificial-intelligence-but-were-afraid-to-ask', 'Tavily', NULL, 'Artificial intelligence is the simulation of natural intelligence in machines that are programmed to learn and mimic the thought patterns of humans. Artificially intelligent machines can be taught to learn from different experiences and perform human-like tasks. In simple terms, artificial intelligence combines computer science with robust datasets which enable us to use the technology for solving all kinds of problems. AI operates in an intelligent and intentional manner and is capable of', NULL, '2026-12-04 16:03:56.536518'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (2, 'Medium', 'https://medium.com/@solutionsedge/what-is-artificial-intelligence-ai-a6e50ef042a2', 'Tavily', NULL, 'In the world of computer science, the term artificial intelligence (AI) is used when a computer, robot, or other machine displays human-like intelligence. More generally, artificial intelligence refers to a computer or machine that imitates how a human behaves or thinks. This includes very human-like functions such as learning from experience, recognizing objects, listening to someone speak and then replying to them, decision making, solving a problem, and so on. These can culminate further [...] Artificial intelligence (AI), also known as machine intelligence, is a branch of computer science that seeks to infuse software with the ability to analyze and understand its environment. The software utilizes predefined rules and search algorithms, or pattern-recognizing machine learning models, in order to make decisions about the analyses.', NULL, '2026-12-04 16:03:56.541821'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (3, 'What is Artificial Intelligence? | Insight', 'https://www.insight.com/en_US/glossary/a/artificial-intelligence.html', 'Tavily', NULL, 'In its current form, AI primarily mimics the ability of humans in performing different tasks, known as machine learning. A computer or robot processes data to train algorithms capable of executing tasks and enhancing their performance over time. Other AI uses include automating machines, analyzing data and processing language. AI can also be used for more complex tasks, such as autonomous driving. [...] By / 2 Jan 2023 / Topics: Artificial Intelligence (AI) , Automation , Digital transformation Artificial Intelligence (AI) is an interdisciplinary field of computer science that involves the development of algorithms capable of performing human-like tasks, such as learning, reasoning, problem solving and decision-making. AI is designed to achieve specific objectives, predictions, recommendations and decisions that impact real-world and virtual environments.', NULL, '2026-12-04 16:03:56.544822'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (4, 'What does Artificial Intelligence mean?', 'https://www.definitions.net/definition/Artificial+Intelligence', 'Tavily', NULL, 'Artificial Intelligence (AI) refers to the simulation of human intelligence in machines that are programmed to think like humans and mimic their actions. This term may also apply to a machine exhibiting characteristics of learning, problem-solving, perception, and manipulation of objects. AI is an interdisciplinary field that includes computer science, psychology, linguistics, philosophy, neuroscience, and artificial psychology. AI technologies include but are not limited to machine [...] AI textbooks define the field as the study of "intelligent agents": any device that perceives its environment and takes actions that maximize its chance of achieving its goals. Colloquially, the term "artificial intelligence" is often used to describe machines that mimic "cognitive" functions that humans associate with the human mind, such as "learning" and "problem solving".As machines become increasingly capable, tasks considered to require "intelligence" are often removed from the definition [...] Artificial intelligence (AI) is intelligence demonstrated by machines, unlike the natural intelligence displayed by humans and animals, which involves consciousness and emotionality. The distinction between the former and the latter categories is often revealed by the acronym chosen. ''Strong'' AI is usually labelled as artificial general intelligence (AGI) while attempts to emulate ''natural'' intelligence have been called artificial biological intelligence (ABI). Leading AI textbooks define', NULL, '2026-12-04 16:03:56.547738'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (5, 'What is Artificial Intelligence (AI)? | Glossary | HPE Canada', 'https://www.hpe.com/ca/en/what-is/artificial-intelligence.html', 'Tavily', NULL, 'Artificial intelligence is a branch of computer science that seeks to simulate human intelligence in a machine. AI systems are powered by algorithms, using techniques such as machine learning and deep learning to demonstrate “intelligent” behavior.', NULL, '2026-12-04 16:03:56.550741'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (6, 'Artificial intelligence', 'https://doi.org/10.1093/hesc/9780198557364.003.0001', 'Crossref', '10.1093/hesc/9780198557364.003.0001', NULL, 1993, '2026-12-04 16:03:56.580331'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (7, 'Artificial Intelligence. Artificial Intelligence Conformity Assessment', 'https://doi.org/10.3403/30483942u', 'Crossref', '10.3403/30483942u', NULL, NULL, '2026-12-04 16:03:56.583892'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (8, 'Artificial Intelligence. Artificial Intelligence Conformity Assessment', 'https://doi.org/10.3403/30483942', 'Crossref', '10.3403/30483942', NULL, NULL, '2026-12-04 16:03:56.586886'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (9, 'Artificial intelligence abstracts', 'https://doi.org/10.1016/0004-3702(87)90098-1', 'Crossref', '10.1016/0004-3702(87)90098-1', NULL, 1987, '2026-12-04 16:03:56.589626'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (10, 'Artificial intelligence', 'https://doi.org/10.1016/0004-3702(86)90034-2', 'Crossref', '10.1016/0004-3702(86)90034-2', NULL, 1986, '2026-12-04 16:03:56.592604'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (11, 'GENERAL STRUCTURE OF CAR ENGINES', 'https://openalex.org/W7219257098', 'OpenAlex', NULL, 'This article expresses thoughts on the general structure of car engines, their types, parts, tasks.', 2025, '2026-12-07 08:38:15.551651'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (12, 'Analysis of structures and application of different types of engines in cars', 'https://doi.org/10.30977/at.2219-8342.2023.52.0.10', 'OpenAlex', 'https://doi.org/10.30977/at.2219-8342.2023.52.0.10', 'Problem. The publication analyzes the structures and application of various types of engines in a car, which allows to determine the structural aspects, features of placement and operation of engines, their future application prospects. Purpose. The purpose of the work is to analyze the design and operation of engines used in modern cars, to determine their advantages and disadvantages, and the prospects for the development and application of various types of engines. Methodology. The approaches adopted in the work to achieve the set goal consist in the analysis of designs of various types of engines of modern cars, their layout and features of their use. Results. The paper includes a comparative analysis of various types of engines used in modern cars. The peculiarity of the design and structure of internal combustion engines, electric cars and hybrid cars is considered. The scheme of the general configuration of electric vehicles, possible configurations of electric vehicles, layout schemes of hybrid cars are given. The advantages and disadvantages of each type of engine, the main prospects for their development and application are shown. Originality. The conducted analysis of the design features of various types of engines that are installed in modern cars allows us to formulate a general idea about the peculiarities of the operation of cars with the considered types of engines. Practical meaning. The obtained results of the analysis and the given advantages and disadvantages in the use of different types of engines allow us to formulate the main directions in the development of structures and the prospects of their application in different types of cars.', 2023, '2026-12-07 08:38:15.556497'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (13, 'Thermometry by CARS in an automobile engine', 'https://doi.org/10.1088/0022-3727/16/9/005', 'OpenAlex', 'https://doi.org/10.1088/0022-3727/16/9/005', 'Temperature measurements in an automobile engine running in normal operating conditions have been obtained by observing the CARS spectra of molecular nitrogen. Pulsed lasers and a broad-band technique have been used to allow the single-pulse measurements necessary for studying combustion behaviour and cycle-to-cycle fluctuations. A fitting technique has been used to determine temperatures from the experimental data, with an uncertainty of about 50 to 100K. The authors discuss the problems that are still unresolved in order to achieve better accuracy: beside experimental refinements a further knowledge of molecular parameters seems to be required.', 1983, '2026-12-07 08:38:15.559832'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (14, 'Motor Car Engine Parameterization Platform Development Based On Digitized Design', 'https://openalex.org/W2390809548', 'OpenAlex', NULL, 'Based on the general design theory,studied the motor car engine digitization modeling technology,uses re-development tool Pro/Toolkit under the Pro/Engineer environment,development motor car engine''s parameterization design system in VC++ translation environment. Analyzed the structure and function of car engine,and proposed a digitization design platform. Provided a method for the digital design system development of other product.', 2010, '2026-12-07 08:38:15.563228'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (15, 'Repair of cars and engines: final qualifying work', 'https://doi.org/10.12737/1014616', 'OpenAlex', 'https://doi.org/10.12737/1014616', 'The general provisions concerning the design of production sites of an auto repair enterprise are outlined, the features of the design of production sites of auto repair production are described. The main goals and objectives of the completion of the final qualification work by students of secondary educational institutions, the sequence of its development are indicated. The structure of the calculation and explanatory note, compiled during the performance of the final qualification work on the design of production sites for the repair of various facilities and for the disassembly and assembly of assembly units, is considered in detail. The issues of technological calculations of production sites are considered in detail. The features of the design of production sites of classes I, II and III are indicated, differences in the organization of work of these sites are shown, the features of calculations used in the development of their projects are given, examples of calculations are given. The development and design of the design part are considered. The measures for occupational health and safety, fire safety and environmental protection are listed. The appendices provide extensive reference material used in the development of the final qualifying work. It is intended for students of secondary vocational educational institutions in the preparation of final qualifying work on the subject "Repair of cars and engines" in the specialty 23.02.03 "Maintenance and repair of cars" and university students in the course work and final qualifying work on the subject "Organization of car repair".', 2022, '2026-12-07 08:38:15.566574'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (16, '40 Basic Parts of The Car Engine with Diagram', 'https://www.theengineeringchoice.com/car-engine-parts', 'Tavily', NULL, 'The different parts that make up your car’s engine consist of: the engine block (cylinder block), combustion chamber, cylinder head, pistons, crankshaft, camshaft, timing chain, valve train, valves, rocker arms, pushrods/lifters, fuel injectors, and spark plugs. ### #1. Engine Block. An engine block is a structure that contains the cylinder, piston, and other internal components of the engine. The engine block is also called a cylinder block. [...] To withstand its heavy workload, the engine must be a robust structure. It consists of two basic parts: the lower, heavier section is the cylinder block, a casing for the engine’s main moving parts; the detachable upper cover is the cylinder head. The cylinder head contains valve-controlled passages through which the air and fuel mixture enters the cylinders, and others through which the gases produced by their combustion are expelled. [...] The engine blocks also have oil galleries and coolant passages. The cylinder head is used to close the upper portion of the cylinder block. A crankcase is attached to the base of the cylinder block. Many other components of the engines are installed inside or on the engine block.', NULL, '2026-12-07 08:38:15.622750'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (17, 'How Internal Combustion Engines Work: Structure and Principles of Car Engines', 'https://www.youtube.com/watch?v=Mdk7ZNnEwO4', 'Tavily', NULL, 'The structure of an internal combustion engine includes: 1. Cylinder: This part is located inside the engine block, combined with the cylinder head and piston crown to form the combustion chamber. Due to continuous operation at very high temperatures, the parts can be damaged. Therefore, grooves are needed around it to conduct coolant and cool the engine. [...] 2. Piston: The piston is a short cylinder that moves inside the cylinder, together with the cylinder to form a sealed combustion chamber in the engine. It receives the energy created from the combustion of fuel and the expansion of gases. 3. Valves: These are components that help open and close the intake and exhaust ports in the engine cylinder, controlling the timing and flow rate of the fuel-air mixture in the engine. [...] Modern car engines generally operate in a four-stroke process: intake - compression - combustion - exhaust. Intake stroke: In this stroke, the intake valve opens and the exhaust valve closes. The piston moves to draw the air-fuel mixture into the cylinder. This intake process begins when the piston is at top dead center and ends when the piston is at bottom dead center.', NULL, '2026-12-07 08:38:15.626570'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (18, 'How Does a Car Engine Work? Types & Parts Explained', 'https://blogs.gomechanic.com/how-does-a-car-engine-work', 'Tavily', NULL, 'A cylinder inside which a piston moves is the primary structure of an engine; other major parts include the spark plug, valve, piston, piston rings, connecting rod, crankshaft, and sump. ## 4. Describe the operation of the car engine on a stepwise basis? Every gasoline-powered car operates on a four-stroke combustion cycle to convert gasoline to movement. The strokes are the intake stroke, compression stroke, combustion stroke, and exhaust stroke. ## 5. Why won’t my engine start? [...] 1. Engine Block Components such as cylinders and the engine core are positioned within the engine block. The cast iron or aluminium alloy solid body of the engine, i.e., the fixed outer casing of the engine, is an indeformable and rigid outer shell of the engine which instils the required internal structure to withstand internal stresses generated by combustion. 1. Cylinder', NULL, '2026-12-07 08:38:15.629642'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (19, 'AE- UNIT- 1- Vehicle Structure and Engines | PPT', 'https://www.slideshare.net/slideshow/ae-unit-1-vehicle-structure-and-engines/276908078', 'Tavily', NULL, 'Front Engine • Engine cooling is simple • Better weight in front – Rear Engine • Single unit to incorporate the clutch, gearbox and final drive assembly. – Central/ Mid engine • sports cars Layout for the Light Passenger Vehicle (Car): Front Engine Front Wheel Drive Front Engine Rear Wheel Drive Layout for the Light Passenger Vehicle (Car): Rear Engine Rear Wheel Drive Four-Wheel Drive [...] – Due to this fact, the automobile is subjected to more shocks which in turn put more strains on the frame – the automobile is needed robust frame and shock absorbers to bear all stresses and strains. DIFFERENT LAYOUTS OF A CAR  Layout for the Light Passenger Vehicle (Car): – Front Engine: – Rear engine – Central or Mid-Engine  Front Engine Front Wheel Drive  Front Engine Rear Wheel Drive  Rear Engine Rear Wheel Drive  Four-Wheel Drive Layout for the Light Passenger Vehicle (Car): [...] Main Components of Chassis 1. Frame. 2. Front suspension. 3. Steering mechanism. 4. Engine, clutch and gear box. 5. Radiator. 6. Propeller shaft. 7. Wheels. 8. Rear and front springs and shock absorber. 9. Differential unit. 10. Universal joint. 11. Brakes and braking systems. 12. Storage battery. 13. Fuel tank. 14. Electrical systems. 15. Silencer. 16. Shock absorbers, fuel tank, petrol and hydraulics pipe cables and some means of mounting these components. Classification of Chassis', NULL, '2026-12-07 08:38:15.632595'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (20, 'How Car Engines Work: Guide to Engine Parts', 'https://fleetrabbit.com/blogs/post/how-car-engines-work-guide-to-engine-parts', 'Tavily', NULL, 'Inline (Straight) Engines: All cylinders are arranged in a straight line. These are common in four-cylinder cars and known for their simplicity and balance. - V Engines: Cylinders are arranged in two banks set at an angle to each other, forming a "V" shape (V6, V8, etc.). These designs allow for more cylinders in a compact space. - Flat (Boxer) Engines: Cylinders are arranged horizontally in two opposing banks. These have a lower center of gravity but take up more width. [...] These strong metal arms connect the pistons to the crankshaft. They must be lightweight yet strong enough to withstand the forces of combustion and the stresses of rapid direction changes. The connecting rod has a small end that attaches to the piston via the wrist pin and a big end that connects to the crankshaft. Most are made from forged steel or powdered metal, while high-performance engines might use titanium rods. ### Crankshaft Converts up-and-down motion into rotational motion [...] This cycle repeats continuously while the engine runs, with each cylinder at a different stage of the process at any given moment to ensure smooth power delivery. ## Key Car Engine Parts and Their Functions Now, let''s explore the essential components that make up a modern car engine: ### Engine Block The foundation of the engine', NULL, '2026-12-07 08:38:15.635657'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (21, 'Testing of non-repeatability of pollution emission from motor-car engines', 'https://doi.org/10.19206/ce-117423', 'Crossref', '10.19206/ce-117423', NULL, 2004, '2026-12-07 08:38:15.638406'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (22, 'Car design: Structure and architecture', 'https://doi.org/10.1016/0191-2607(84)90027-x', 'Crossref', '10.1016/0191-2607(84)90027-x', NULL, 1984, '2026-12-07 08:38:15.641452'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (23, 'Tendencies in development of energy assistance systems in an electric car', 'https://doi.org/10.19206/ce-145714', 'Crossref', '10.19206/ce-145714', NULL, 2022, '2026-12-07 08:38:15.721710'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (24, 'Beware of cats in car engines during cold weather!', 'https://doi.org/10.32739/uha.id.58059', 'Crossref', '10.32739/uha.id.58059', NULL, 2025, '2026-12-07 08:38:15.725135'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (25, 'Effect of Fuel Molecular Structure on Soot Formation in Gas Turbine Engines', 'https://doi.org/10.1115/80-gt-62', 'Crossref', '10.1115/80-gt-62', NULL, 1980, '2026-12-07 08:38:15.727920'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (26, 'Is Your Car Frequently Overheating? Here is How to Fix It', 'https://openalex.org/W4220669332', 'OpenAlex', NULL, 'As your car draws power from the engine’ combustion process, there is always be heat due to the burning of fuel. However, the cooling system does its work to keep the extra heat away to allow your car’s engine function properly. However, you won’t be in the middle of nowhere with an overheating car. The cooling system has a task to do to manage the excessive heat from your. But, there may be some instances when it may stop working and lead to a heated condition. A car utilizes two ways to cool its engine. One is using the coolant or antifreeze. It is a liquid to manage the temperature once it comes in contact with engine. Other is the engine oil that also helps in getting things cool down. However, a cooling system failure is not just one reason behind an overheated car. There are a whole lot of reasons that might be cause a car to overheat. Read on these factors here. Defective Thermostat This part of your car cooling system manages the flow of the coolant. It controls the flow of the coolant, especially when the engine heats. It consist a valve that does the trick when to open and get closed as per requirement. Due to unexpected reasons, if the thermostat cannot its work properly, your cars will surely going to heat. The engine radiator might not get the proper supply of coolant and surely won’t cool the engine. However, if you have noticed overheating more frequently, just utilize a specialist service at Service My Car. Moreover, you can utilize the car scanning and diagnostics service during car maintenance to prevent such a condition in advance. Malfunctioning Radiator Radiator performs its duty to cool down the hot coolant. In general, the coolant tries to absorb the temperature of the engine. Then, it runs through the radiator so the fan can blow coolant’s heat out in the environment. However, if a radiator or its fan has any defect, the coolant cannot get the heat blown out and remains hot. Besides, there might be some sort of leakage of coolant around the radiator. It surely does not help a car’s engine to become cool. However, it is always worth to approach a service centre such as Service My car for an instant car repair and avoid the bad situation such as overheating. Terrible Water Pump To get a car engine work properly, it is necessary for the coolant to flow through the cooling system. However, the water pump takes this responsibility. In case, the water pump is damaged, the coolant cannot circulate through the engine. It surely does not get your car’s engine cool down. Look for a specialized service to get your vehicle working fine as soon as possible. Low Engine Oil Engine oil does more than that just a lubricant between many moving parts of an engine. It also helps in managing the temperature to some extent. The engine oil keeps the internal temperature under control. However, a low level of engine oil surely does not have the capacity to perform its tasks. Low or extensively used oil cannot stop the internal temperature to rise. This leads to an overheating condition and eventually damage to the engine internally. However, your car goes for a car oil change during the routine car service. In case, the engine oil has gone low, you should come to a service centre as soon as possible so that you can avoid the expensive car engine repair. Low Level or Wrong Coolant A coolant works under the hood to calm down a car’s engine. However, there might be a leakage somewhere around the engine. This might not be visible while you just experience an overheated engine. Besides, your car’s engine might be overheating even after exchanging the coolant too. Not Sure about the cause! It is a wrong coolant, you have used in your car. This might require some sort of expertise to get to know more about the issue. You can come to the Service My Car for a quick inspection and our experts help in getting the entire flush out of cooling system to replace the proper one. Worn Out Hoses Cooling system entirely relies on the many hoses to do the job. These hoses help in propelling the coolant through the system. However, a mere wear in any the hose has the adverse effect to entire system. It leaks the coolant to reduce it in quantity. Therefore, it is worth considering that the worn hoses might lead to an overheating condition. You have to be sure about the issue by visiting the Service My Car at the earliest. Faulty Engine Coolant Temperature Sensor Modern cars are equipped with the sensor that sends the information to the ECU (Electronic Control Unit). One such task is to assist the ECU to determine when to turn on or shut the cooling fan. Sensors sense the coolant temperature to intimate the computer about the condition. However, if a sensor fails, the whole process may get jeopardize. This surely causes car to overheat in no time. However, an engine diagnosis is a sure shot remedy to many technical issues including sensor failure. You can easily avail it at Service My Car. A car might overheat dues to many reasons as above stated. Some might have normal impact while others might be hazardous enough to make a hole in your pocket. While a car service might let you keep ahead of these issue. But, if you take timely action, you may avoid loses. Just call us or book a service online. If you are looking for any kind of car polishing muscat then you can get help from car service provider such as Service My Car, omanicar, autoresort and more. Enable GingerCannot connect to Ginger Check your internet connection or reload the browserDisable in this text fieldRephraseRephrase current sentence25Edit in Ginger×', 2020, '2026-12-07 08:41:44.307296'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (27, 'Replacing the Engine in Your Car While You Are Still Driving It', 'https://doi.org/10.18429/jacow-icalepcs2015-thhc2o03', 'OpenAlex', 'https://doi.org/10.18429/jacow-icalepcs2015-thhc2o03', 'Replacing your accelerator''s timing system with a completely different architecture is not something that happens very often. Perhaps even rarer is the requirement that the replacement not interfere with the accelerator''s normal operational cycle. In 2014, The Los Alamos Neutron Science Center (LANSCE) began the first phase of a multi-year rolling upgrade project which will eventually result in the complete replacement of the low-level RF system, the timing system, the industrial I/O system, the beam-synchronized data acquisition system, the fast-protect reporting system, and much of the diagnostic equipment. These projects are mostly independent of each other, with their own installation schedules, priorities, and time-lines. All of them, however, must interface with the timing system. This paper will focus on the timing system replacement project, its conversion from a centralized discrete signal distribution system to a more distributed event-driven system, and the challenges faced by having to interface with both the old and new equipment until the upgrade is completed.', 2015, '2026-12-07 08:41:44.311691'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (28, 'What Does The Type Of Exhaust Smoke Emitted By Your Car Tell You? Let''s Find Out!', 'https://doi.org/10.5281/zenodo.7078159', 'OpenAlex', 'https://doi.org/10.5281/zenodo.7078159', 'If there are alternatives, you might enjoy changing the colour of your car. However, there are some shades that you might not prefer. These are the colours of smoke that your car emits. The majority of the time, it is invisible until it turns blue, black, or blue. A sudden change in the colour of your car''s exhaust is not a good sign. There are some sorts of messages that require the proper interpretation. If the colours on your car''s smoke start to change, especially near the tailpipe, this is indicative of important things like problems with the engine or exhaust system. However, the strange exhaust smoke may be coming from your exhaust, especially when the car is moving. And, there are enough chances that you might be concerned about the next car repair bill. However, diesel and gasoline-powered vehicles frequently emit smoke from their tailpipes. However, an excess suggests that there is a problem with your car. To find the best solution at the right time, you must first understand the problem. Here is a brief diagnosis of the types of smoke your vehicle might emit. Why Does A Vehicle Emit White Smoke? However, the most common colour of smoke should be transparent. White smoke is the result of the condensation when you start a cold engine and it turns the water into steam inside the exhaust system. However, such smoke appears for some time until the whole vapour is fully condensed. However, such smoke is not a cause for concern, but a frequent occurrence is a hint of excess vapour condensation inside the exhaust system and may lead to premature corrosion. Is It The Blue Smoke From Your Tailpipe? Blue smoke occasionally emanates from the exhaust. However, it does raise serious concerns about some severe underlying problems. But it''s important to consider how an engine''s internal combustion works. The fuel-to-air mixture is burned inside the chamber during internal combustion. A by-product of the process is smoke. However, the smoke that emerges from the exhaust should be colourless. Blue smoke is due to your car''s underlying issues. Usually, engine oil overflow or leakage is to blame. In the event that engine oil enters the combustion chamber, it ignites with the fuel and emits the blue smoke. Most frequently, worn-out valve seals, damaged head gaskets, or damaged pistons are found to be the culprits. On the other hand, if it is spilled here and there under the hood, an engine overflow could catch fire. A professional evaluation, however, is something to take into account in order to identify the genuine problem and prevent further engine damage. Additionally, you avoid paying for a costly car engine repair. Is It Black Smoke From Your Exhaust? The excess fuel burned during internal combustion results in the darkest shade of black smoke. This irregularity, however, is caused by an incorrect fuel-to-air ratio. This problem may be caused by a variety of factors, including a fuel injector that is delivering more fuel than necessary or faulty intake valves that are not letting in enough air. This might be a problem with the fuel regulator, or a clogged air filter might be preventing enough airflow. The failure of fuel and air flow in some engines has led to serious injuries, despite the fact that many mechanics acknowledge the possibility of engine repair. Moreover, it always results in higher fuel economy if the fuel-to-air mixture is malfunctioning. Never delay the necessary inspection at Service My Car. You can avail expert service in terms of car repair as well as on-demand air filter replacement. If you are also looking for any kind of car service then you can get help from car service providers such as Service My Car, Servicingstop, Book My Garage, and more. Is That Grey Smoke Coming Out Of The Tail Pipe? Continuous grey smoke emission is a sign of the head gasket failure. A leaking head gasket allows coolant to enter the combustion chamber. Here it goes under immense heat and burns before turning to a whitish grey smoke. Additionally, if the amount of coolant decreases, the cooling capacity may start to decline. In the summer, a coolant leak could easily lead to an overheated engine, leaving you stranded on the side of the road. Heavy white or grey exhaust smoke coming from your tailpipe may also be an indication of an issue with your combustion chamber. If there is any damage to the block or cylinder head, both are extremely serious issues that require immediate attention. You might incur repair costs if you wait too long. However, any type of smoke might be useful to avert a possible breakdown. But, such events are more related to the improper care of a vehicle. A stressed component is more prone to premature wear and tear. But, if there is proper car maintenance, a vehicle displays a lower probability of problems, including emitting colour issues. A vehicle in good shape has a high tendency to serve you in the long run while you have to spend less on repairs. However, excessive smoke also puts your vehicle on alert while you are emitting more carbon dioxide than the permissible limit. It is not wise to ignore excessive smoke coming from your car if you see it. Typically, it is the exhaust system''s distress signal. Take your car to a reliable service such as Service My Car if you believe the exhaust system is malfunctioning. Besides, you can contact Service My Car on our app or website for an exclusive quote for a car service.', 2022, '2026-12-07 08:41:44.315185'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (29, 'Hold the Door! Fingerprinting Your Car Key to Prevent Keyless Entry Car Theft', 'https://doi.org/10.14722/ndss.2020.23107', 'OpenAlex', 'https://doi.org/10.14722/ndss.2020.23107', 'Recently, the traditional way to unlock car doors has been replaced with a keyless entry system which proves more convenient for automobile owners. When a driver with a key fob is in the vicinity of the vehicle, doors automatically unlock on user command. However, unfortunately, it has been shown that these keyless entry systems are vulnerable to signal relaying attacks. While it is evident that automobile manufacturers incorporate preventative methods to secure these keyless entry systems, they continue to be vulnerable to a range of attacks. Relayed signals result in valid packets that are verified as legitimate, and this makes it is difficult to distinguish a legitimate door unlock request from a malicious signal. In response to this vulnerability, this paper presents an RF fingerprinting method (coined HOld the DOoR, HODOR) to detect attacks on keyless entry systems the first attempt to exploit the RF fingerprint technique in the automotive domain. HODOR is designed as a sub authentication method that supports existing authentication systems for keyless entry systems and does not require any modification of the main system to perform. Through a series of experiments, the results demonstrate that HODOR competently and reliably detects attacks on keyless entry systems. HODOR achieves both an average false positive rate (FPR) of 0.27 percent with a false negative rate (FNR) of 0 percent for the detection of simulated attacks, corresponding to current research on keyless entry car theft.', 2020, '2026-12-07 08:41:44.318539'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (30, 'Wireless AI in Smart Car: How Smart a Car Can Be?', 'https://doi.org/10.1109/access.2020.2978531', 'OpenAlex', 'https://doi.org/10.1109/access.2020.2978531', 'In the era of the Internet of Things (IoT), billions of smart devices connect, interact, and exchange data with each other. As “things” get connected together, intelligent systems and technologies have been developed to exploit the rich information in the collected data, perceive what is happening in the surroundings, and finally take actions to maximize their own utility. Thanks to the ubiquitous wireless signals and the prevalence of wireless devices, wireless sensing becomes more popular among the various approaches that have been adopted in the IoT to measure the surrounding environment. Because human activities interact with wireless signals and introduce distinct patterns to the propagation, analyzing how wireless channel state information (CSI) responds to human activities enables many IoT applications. Recently, radio analytics has been proposed as a promising technique that exploits multipath as virtual antennas, extracts various features from wireless signals, and reveals rich environmental information. As automobiles continue to play an important role nowadays, manufacturers have been seeking emerging techniques for IoT applications that support drivers and enhance safety. The interior of an automobile can be viewed as a special indoor environment where most of the multipaths are restricted inside by the metal exterior. In this article, we introduce the concept of wireless artificial intelligence (AI) and demonstrate its concept in a smart car scenario where information about drivers and passengers is collected by commercial Wi-Fi devices deployed in the car. The proposed wireless AI system is capable of identifying authorized drivers based on radio biometric information. Vital signals of human introduce periodic patterns to the wireless CSI. By extracting the vital sign from wireless signals, the proposed wireless AI system can monitor the driver''s state, count number of people in the car, and detect a child left in an unattended car.', 2020, '2026-12-07 08:41:44.321501'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (31, 'HOW A CAR ENGINE WORKS', 'https://di-uploads-pod11.s3.us-east-1.amazonaws.com/marinochryslerjeepdodgeram/uploads/2019/08/Marino-CDJR-eBook_HowCarEngineWorks.pdf', 'Tavily', NULL, 'Its basic principle is to draw in air through an intake valve, then have it enter a cylinder where it’s combined with fuel. In most vehicles, that fuel is gasoline. Next, a reaction is created when the spark plugs light this combination. This tiny explosion is what creates the energy that powers your car. The process is then repeated and the energy that was created leaves the chamber and exits your car through the tailpipe. There are a lot of parts that go into making this work and keeping this [...] out your exhaust at the end of the cycle. •  Pistons – Every one of your cylinders has a piston moving up and down inside it. This solid metal part is at the center of the combustion cycle. •  Crankshaft – The crankshaft is attached to the base of each piston by a connecting rod. The motion of the crankshaft is what’s used to control when the pistons go up and when they come down. •   Spark Plugs – The spark plugs are located at the top of the cylinders. As their name suggests, they provide [...] Most automobiles run on a 4-stroke combustion cycle. This is also sometimes referred to as an Otto cycle. Besides being an appropriate-sounding name, it’s in honor of Nikolaus Otto, who first invented the cycle in 1867. There are four steps to the process: 1.  The first motion is called the Intake Stroke. Here, the piston is at the top of the cylinder. The intake valve then opens to allow air in. The piston then lowers down to draw air into the cylinder. 2.  Next, there’s the Compression', NULL, '2026-12-07 08:41:44.326698'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (32, 'How a Car Engine Works- In The Simplest Explanation', 'https://www.youtube.com/watch?v=MmXpnmXvcfM', 'Tavily', NULL, 'spark plug fires, igniting the fuel. A controlled explosion pushes the piston down. This is the moment energy is converted into motion. Four, exhaust stroke. The exhaust valve opens. The piston moves up again, pushing out burned gases, and then the cycle starts again over and over, thousands of times every minute. In fact, in a standard four-cylinder engine running at 3,000 RPM, each cylinder completes 50 power strokes per second, pistons move up and down, but your wheels spin in circles. [...] spin in circles. That''s where the crankshaft comes in. It converts the piston''s vertical motion into rotational motion, which travels through the transmission and finally to the wheels. Think of it like a seessaw turning into a spinning wheel. All this happens in milliseconds. Every cylinder firing perfectly timed with the others. The synchronization is what keeps your engine running smoothly. Engines are made up of dozens of components that all work together. Cam shaft and timing belt controls [...] the fuel burns inside the engine itself. The engine repeats this cycle thousands of times per minute. The four strokes are one intake stroke. The piston moves down opening the intake valve. Air and fuel flow into the cylinder. Imagine filling a small chamber with a precise mixture of gasoline and air. Two. Compression stroke. The piston moves up compressing the air fuel mixture. Compression makes the tiny explosion stronger, producing more power. Three, power stroke. The spark plug fires,', NULL, '2026-12-07 08:41:44.330854'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (33, 'Here’s How Your Car Engine Works', 'https://www.theengineeringchoice.com/how-does-a-car-engine-work', 'Tavily', NULL, 'The combustion process creates a high-pressure force that pushes the pistons down, which in turn rotates the crankshaft. The crankshaft is connected to the car’s transmission, which sends the power to the wheels to move the vehicle. As the pistons move up and down, the valves open and close to allow the air and fuel in, and the exhaust gases out. The exhaust gases then flow through the exhaust system and out of the car through the tailpipe. [...] The different parts that make up your car’s engine consist of: the engine block (cylinder block), the combustion chamber, the cylinder head, pistons, the crankshaft, the camshaft, the timing chain, the valve train, valves, the rocker’s arms, pushrods/lifters, fuel injectors, and spark plugs. [...] The combustion process releases a large amount of energy in the form of heat and pressure. This energy is used to drive the pistons up and down, which in turn powers the crankshaft and eventually the wheels of the car. The movement of the pistons is what gives the car the power to move. ### 4. Crankshaft.', NULL, '2026-12-07 08:41:44.333890'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (34, 'How a Car Engine Works', 'https://www.ebay.com/motors/blog/diy/how-a-car-engine-works', 'Tavily', NULL, '1. Intake - The air-fuel mixture is brought through the intake valves and sent to the cylinders. 2. Compression - The intake and exhaust valves are both closed during this stroke. The pistons move up, and the air-fuel mixture becomes compressed toward the plugs. 3. Combustion - The plugs ignite the mixture with a small explosion. This force pushes the pistons down. [...] Inside the engine, a mixture of fuel and air ignites. This combusts the fuel, and the released energy is converted into torque, otherwise referred to as mechanical energy. The ICE has fixed cylinders with moving pistons. Mechanical energy pushes the pistons, causing the crankshaft to rotate. The gears are then pushed into motion to make the wheels move.', NULL, '2026-12-07 08:41:44.336869'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (35, 'The 4-Stroke Secret: How A Car Engine REALLY Works', 'https://www.youtube.com/watch?v=8r6tGqalq6E', 'Tavily', NULL, '[3:38] superheated air fuel mixture. The resulting rapid explosion forces the piston violently down the cylinder. This [3:46] is the power that is generated. It''s the only stroke of the four that actually produces usable work. The force exerted [3:54] on the piston drives the connecting rod, powerfully rotating the crankshaft. This rotational force is what drives the [4:01] flywheel and eventually your car''s wheels. [...] [1:15] head which houses the intake and exhaust valves and the spark plug. The piston moves up and down inside the cylinder [1:23] like a plunger. This motion is transferred through the connecting rod to the crankshaft which is essentially a [1:30] cleverly shaped axle. The linear up and down motion of the piston is converted by the crankshaft into the rotary motion that ultimately turns your wheels. [1:43] Now that we know the players, let''s explore the four crucial acts of the cycle. [...] [4:31] through the tailpipe. Once the piston reaches TDC, the exhaust valve closes, the intake valve opens, and the entire [4:39] four- stroke cycle, intake, compression, power, exhaust, begins again thousands of times per minute. [4:50] If a single cylinder only produces power on one of the four strokes, how does the engine keep running smoothly? The secret [4:57] to a car''s continuous smooth power deliver', NULL, '2026-12-07 08:41:44.339808'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (36, 'You will soon be able to power your house with your electric car. Here’s how', 'https://doi.org/10.64628/aa.gckwmphsn', 'Crossref', '10.64628/aa.gckwmphsn', NULL, 2024, '2026-12-07 08:41:44.342724'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (37, 'CAR-T cell therapy is revolutionising cancer treatment – here’s how it works', 'https://doi.org/10.64628/aao.4apt7vp4k', 'Crossref', '10.64628/aao.4apt7vp4k', NULL, 2025, '2026-12-07 08:41:44.345834'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (38, 'AI-generated images can exploit how your mind works − here’s why they fool you and how to spot them', 'https://doi.org/10.64628/aai.h9qx5fqex', 'Crossref', '10.64628/aai.h9qx5fqex', NULL, 2025, '2026-12-07 08:41:44.348924'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (39, 'No, you can’t blame all your health issues on ‘high cortisol’. Here’s how the hormone works', 'https://doi.org/10.64628/aa.mvuv6c5p9', 'Crossref', '10.64628/aa.mvuv6c5p9', NULL, 2023, '2026-12-07 08:41:44.422736'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (40, 'You can’t beat the bank by paying $1 a day extra on your mortgage. Here’s how compound interest really works', 'https://doi.org/10.64628/aa.ffwvkrtjv', 'Crossref', '10.64628/aa.ffwvkrtjv', NULL, 2023, '2026-12-07 08:41:44.425884'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (41, 'Encyclopedia of Volcanoes', 'https://doi.org/10.1063/1.1325206', 'OpenAlex', 'https://doi.org/10.1063/1.1325206', 'R.D. Ballard, Foreword. Origin and Transport of Magma: H. Sigurdsson, B. Houghton, H. Rymer, J. Stix, and S. McNutt, Introduction. H. Sigurdsson, The History of Volcanology. R. Jeanloz, Mantle of the Earth. P. Asimov, Melting the Mantle. M. Daines, Migration of Melt. M. Perfit and J. Davidson, Tectonics and Volcanism. N.W. Rogers and C.J. Hawkesworth, Composition of Magmas. T.L. Grove, Origin of Magmas. P.J. Wallace and A.T. Anderson, Volatiles in Magmas. F.J. Spera, Physical and Thermodynamic Properties of Magmas. B.D. Marsh, Reservoirs of Magma and Magma Chambers. M.J. Rutherford and J. Gardner, Rates of Magma Ascent. C. Carrigan, Plumbing Systems. C. Jaupart, Magma at Shallow Levels. Eruption: T. Simkin and L. Siebert, Active Volcanoes on the Earth. D.M. Pyle, Sizes of Volcanic Eruptions. H. Sigurdsson, Episodes of Volcanism. Effusive Volcanism: G.P.L. Walker, Basaltic Volcanoes and Volcanic Systems. C. Kilburn, Lava Flows. J. Fink and S. Anderson, Domes and Coulees. J. Wolff and J. Sumner, Spatter-Fed Lavas and Fire-Fountaining. C. Conner and M. Conway, Basaltic Volcanic Fields. P. Hooper, Flood Basalt Provinces. R. Batiza and J. White, Submarine Lavas and Hyaloclastite. R. Schmidt and H.-U. Schmincke, Seamounts, Submarine Volcanoes, and Volcanic Islands. J. Smellie, Sub-Glacial Eruptions. Explosive Volcanism: Cashman, B. Sturtevant, P. Papale, and O. Navon, Magmatic Fragmentation. M.M. Morrisey, B. Zimoriski, K. Wohletz, and R. Buettner, Phreatomagmatic Fragmentation. S. Vergniolle and M. Mangan, Strombolian and Hawaiian Eruptions. M.M. Morrissey and L.G. Mastin, Vulcanian Eruptions. Cioni, P. Marianelli, R. Santecroce, and A. Sbrana, Plinian Eruptions. J.D.L. White and B. Houghton, Pyroclastic Eruptions. B.F. Houghton, C.J.N. Wilson, R.T. Smith, and J.S. Gilbert, Phreatoplinian Eruptions. S. Carey and M.I. Bursik, Volcanic Plumes. C.J.N. Wilson and B.F. Houghton, Pyroclastic Transport and Deposition. B.F. Houghton, C.J.N. Wilson, and D.M. Pyle, Fall Deposits. G. Valentine and R.V. Fisher, Deposits of Surges and Directed Blasts. A. Freundt, S.N. Carey, and C.J.N. Wilson, Ignimbrites and Deposits of Block-and-Ash Flows. J.W. Vallance, Lahar Deposits. T. Ui and M. Yoshimoto, Debris Avalanche Deposits. S. Carey, Volcaniclastic Sedimentation Around Island Arces. P.W. Lipman, Calderas. J.P. Davidson and S. Da Silva, Composite Cones. D. Vespermann and H.U. Schmincke, Scoria Cones and Tuff Rings. Extraterrestrial Volcanism: P.D. Spudis, Volcanism on the Moon. R. Lopes-Gautier, Volcanism on IO. L. Crumpler, Volcanism on Venus.J.R. Zimbelman, Volcanism on Mars.P. Geissler, Cryovolcanism in the Outer Solar System. Volcano Interactions: P. delMelle and J. Stix, Volcanic Gases. F. Goff and C. Janik, Geothermal Systems. P. Browne and M. Hochstein, Surface Manifestations. D. Butterfield, Submarine Hydrothermal Vents. P. delMelle and A. Bernard, Volcanic Lakes. N.C. White and R.J. Harrington, Mineral Deposits Associated with Volcanism. Volcanic Hazards: T.P. Miller and T.J. Casadevall, Volcanic Ash Hazards to Aviation. M.J. Mills and O.B. Toon, Volcanic Aerosol and Global Atmospheric Effect. S. Nekada, Hazards from Pyroclastic Flows and Surges. D. Peterson and R.I. Tilling, Lava Flow Hazards. K. Rodolfo, Lahars and Jokulhlaup Hazards. H. Rymer and G. Williams-Jones, Volcanic Gas Hazards. J.E. Beget, Volcanic Tsunamis. S.R. McNutt, Volcanic Seismicity. P. Baxter, Impacts of Eruptions on Human Health. M. Arthur, The Volcanic Contribution to the Sulfur and Carbon Geochemical Cycle. I. Thornton, The Ecology of Volcanoes-Biological Recovery and Colonization. M. Rampino and S. Self, Volcanism and Biotic Extinction. Eruption Response and Mitigation: S.R. McNutt, Seismic Monitoring. J.B. Murray, C.A. Locke, and H.Rymer, Ground Deformation, Gravity, and Magnetics. J. Stix and H. Gaonach, Gas, Plume, and Thermal Monitoring. S. McNutt, J. Stix, and H. Rymer, Synthesis of Volcano Monitoring. C. Newhall, Volcano Warnings. S. de la Cruz, R. Quaas, and R. Meli, Volcanic Crisis Management. R. Blong, Volcanic Hazards and Risk Management. D. Johnson and K. Ronan, Risk Education and Intervention. Economic Benefits and Cultural Aspects of Volcanism: S. Arnorsson, Exploitation of Geothermal Resources. C-l. Ping, Volcanic Soils. J. Dehn and S.R. McNutt, Volcanic Materials for Commerce and Industry. H. Sigurdsson and R. Lopes-Gautier, Volcanoes and Tourism. S. Harris, Archaeology and Volcanism. H. Sigurdsson, Volcanoes in Art. H. Sigurdsson and R. Lopes, Volcanoes in Literature and Film. Appendices: Units and Physical Properties of the Earth Volcanoes of the Earth.', 2000, '2026-12-12 17:09:17.919894'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (42, 'Encyclopedia of volcanoes', 'https://doi.org/10.5860/choice.37-5414', 'OpenAlex', 'https://doi.org/10.5860/choice.37-5414', 'Volcanoes are unquestionably one of the most spectacular and awe-inspiring features of the physical world. Our paradoxical fascination with them stems from their majestic beauty and powerful, sometimes deadly, destructiveness. Notwithstanding the tremendous advances in volcanology since ancient times, some of the mystery surrounding volcanic eruptions remains today. The Encyclopedia of Volcanoes summarizes our present knowledge of volcanoes; it provides a comprehensive source of information on the causes of volcanic eruptions and both the destructive and beneficial effects. The early chapters focus on the science of volcanism (melting of source rocks, ascent of magma, eruption processes, extraterrestrial volcanism, etc.). Later chapters discuss human interface with volcanoes, including the history of volcanology, geothermal energy resources, interaction with the oceans and atmosphere, health aspects of volcanism, mitigation of volcanic disasters, post-eruption ecology, and the impact of eruptions on organismal biodiversity. * Provides the only comprehensive reference work to cover all aspects of volcanology * Written by nearly 100 world experts in volcanology * Explores an integrated transition from the physical process of eruptions through hazards and risk, to the social face of volcanism, with an emphasis on how volcanoes have influenced and shaped society * Presents hundreds of color photographs, maps, charts and illustrations making this an aesthetically appealing reference * On-line supplement includes additional multimedia * Glossary of 3,000 key terms with definitions of all key vocabulary items in the field is included', 2000, '2026-12-12 17:09:17.925609'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (43, 'Encyclopedia of Volcanoes', 'https://doi.org/10.1029/00eo00168', 'OpenAlex', 'https://doi.org/10.1029/00eo00168', '“A remarkable milestone.” “The list of contributors is a who''s who of volcanology” “This is the most important volcano book of the century.” These are but a few of the glowing accolades given in the promotional literature that accompanied the review copy of this book. What is remarkable is that the Encyclopedia ofVolcanoes lives up to its press clippings and is, indeed, a book that “will truly be the authoritative reference book on volcanology for a long time to come.” Perhaps the book''s only shortcoming is that its sheer size and moderately high cost may prevent its distribution to a wider audience.', 2000, '2026-12-12 17:09:17.929462'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (44, 'The encyclopedia of volcanoes (second edition)', 'https://doi.org/10.2478/logos-2019-0018', 'OpenAlex', 'https://doi.org/10.2478/logos-2019-0018', 'Book review: The encyclopedia of volcanoes (second edition), by Haraldur Sigurdsson, Bruce Hought-on, Steve McNutt, Hazel Rymer and John Stix (Eds.), 2015. Academic Press, USA. 1,456 pages. Hardback: price $133,00, ISBN 978-0123859389.', 2019, '2026-12-12 17:09:17.933013'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (45, 'The Encyclopedia of Volcanoes - Guide', 'https://booksite.elsevier.com/9780126431407/netscape4/Contents/guide.htm', 'Tavily', NULL, 'Guide to the Encyclopedia The Encyclopedia of Volcanoes is a complete reference guide to this subject, including studies of the origin and transport of magma, of eruptions, and of effusive volcanism and explosive volcanism. Other sections of the work discuss extraterrestrial volcanism, volcano interactions, volcanic hazards, eruption response and mitigation, and economic and cultural aspects of volcanism.', NULL, '2026-12-12 17:09:17.936357'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (46, 'Encyclopedia of Volcanoes - Haraldur Sigurdsson, Bruce Houghton, Hazel Rymer, John Stix, Steve McNutt - Google Livres', 'https://books.google.com/books/about/Encyclopedia_of_Volcanoes.html?hl=fr&id=02xTBVaPn50C', 'Tavily', NULL, '# Encyclopedia of Volcanoes Through its thematic organization around the melting of the earth, it provides a comprehensive source of information on the multidisciplinary influences of volcanic eruptions both the destructive as well as the beneficial aspects.The majority of the chapters focus on the geoscience-related aspects of volcanism (radioactive heat source, melting rock, ascent of magma, surface phenomena associated with exiting magma, extraterrestrial volcanism, etc.). [...] In addition to its appeal to educators, students, and professional and amateur scientists, the Encyclopedia of Volcanoes functions as an important information resource for administrators and officials responsible for developing and implementing volcanic hazard mitigation around the world. The first and only reference work to cover all aspects of volcanology More than 80 separate peer-reviewed articles all original contributions by leading authors from major institutions of science around the [...] world, commissioned for this work An integrated transition from the volcanic process through hazards, risk, and societal impacts, with an emphasis on how volcanoes have influenced and shaped society Convenient single-volume format with topics arranged thematically articles provide coverage of nine different aspects of volcanology Each entry in the Encyclopedia begins with an outline of the article content and a concise definition of the subject of the article 3,000 Glossary', NULL, '2026-12-12 17:09:17.998116'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (47, 'The Encyclopedia of Volcanoes | ScienceDirect', 'https://www.sciencedirect.com/book/edited-volume/9780123859389/the-encyclopedia-of-volcanoes', 'Tavily', NULL, '# Key Features - Provides the only comprehensive reference work to cover all aspects of volcanology - Written by nearly 100 world experts in volcanology - Explores an integrated transition from the physical process of eruptions through hazards and risk, to the social face of volcanism, with an emphasis on how volcanoes have influenced and shaped society [...] # Description The Encyclopedia of Volcanoessummarizes our present knowledge of volcanoes; it provides a comprehensive source of information on the causes of volcanic eruptions and both the destructive and beneficial effects. The early chapters focus on the science of volcanism (melting of source rocks, ascent of magma, eruption processes, extraterrestrial volcanism, etc.). [...] Later chapters discuss human interface with volcanoes, including the history of volcanology, geothermal energy resources, interaction with the oceans and atmosphere, health aspects of volcanism, mitigation of volcanic disasters, post-eruption ecology, and the impact of eruptions on organismal biodiversity. ### Actions for selected chapters /', NULL, '2026-12-12 17:09:18.004032'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (48, 'The Encyclopedia of Volcanoes | ScienceDirect', 'https://www.sciencedirect.com/book/9780123859389/the-encyclopedia-of-volcanoes', 'Tavily', NULL, '# Key Features - Provides the only comprehensive reference work to cover all aspects of volcanology - Written by nearly 100 world experts in volcanology - Explores an integrated transition from the physical process of eruptions through hazards and risk, to the social face of volcanism, with an emphasis on how volcanoes have influenced and shaped society [...] # Description The Encyclopedia of Volcanoessummarizes our present knowledge of volcanoes; it provides a comprehensive source of information on the causes of volcanic eruptions and both the destructive and beneficial effects. The early chapters focus on the science of volcanism (melting of source rocks, ascent of magma, eruption processes, extraterrestrial volcanism, etc.).', NULL, '2026-12-12 17:09:18.007782'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (49, 'The Encyclopedia of Volcanoes | NHBS Academic & Professional Books', 'https://www.nhbs.com/en/the-encyclopedia-of-volcanoes-book?bkfno=222425', 'Tavily', NULL, '# The Encyclopedia of Volcanoes ## About this book The Encyclopedia of Volcanoes summarizes our present knowledge of volcanoes; it provides a comprehensive source of information on the causes of volcanic eruptions and both the destructive and beneficial effects. The early chapters focus on the science of volcanism (melting of source rocks, ascent of magma, eruption processes, extraterrestrial volcanism, etc.). [...] The early chapters focus on the science of volcanism (melting of source rocks, ascent of magma, eruption processes, extraterrestrial volcanism, etc.). Later chapters discuss human interface with volcanoes, including the history of volcanology, geothermal energy resources, interaction with the oceans and atmosphere, health aspects of volcanism, mitigation of volcanic disasters, post-eruption ecology, and the impact of eruptions on organismal biodiversity [...] ## Contents 1. Melting the Earth’s Upper Mantle / Timothy L. Grove and Christy B. Till 2. Migration of Melt / Martha J. Daines and Matej Pec 3. Plate Tectonics and Volcanism / Peter C. LaFemina 4. The Composition and Origin of Magmas / Nick Rogers 5. Thermodynamic and Transport Properties of Silicate Melts and Magma / Charles E. Lesher and Frank J. Spera 6. Chemical Thermodynamics and the Study of Magmas / Mark S. Ghiorso and Guilherme A.R. Gualda', NULL, '2026-12-12 17:09:18.011366'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (50, 'Volcanoes in Art', 'https://doi.org/10.1016/b978-0-12-385938-9.00077-8', 'Crossref', '10.1016/b978-0-12-385938-9.00077-8', NULL, 2015, '2026-12-12 17:09:18.014903'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (51, 'Volcanoes, Ancient People, and Their Societies', 'https://doi.org/10.1016/b978-0-12-385938-9.00076-6', 'Crossref', '10.1016/b978-0-12-385938-9.00076-6', NULL, 2015, '2026-12-12 17:09:18.022727'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (52, 'The Encyclopedia of Volcanoes', 'https://doi.org/10.1016/c2015-0-00175-7', 'Crossref', '10.1016/c2015-0-00175-7', NULL, 2015, '2026-12-12 17:09:18.026383'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (53, 'Volcanoes in Literature and Film', 'https://doi.org/10.1016/b978-0-12-385938-9.00078-x', 'Crossref', '10.1016/b978-0-12-385938-9.00078-x', NULL, 2015, '2026-12-12 17:09:18.096590'::timestamp);
INSERT INTO research_sources ("id", "title", "url", "provider", "doi", "abstract_or_snippet", "publication_year", "created_at") VALUES (54, 'Volcanoes', 'https://doi.org/10.4135/9781412939591.n1218', 'Crossref', '10.4135/9781412939591.n1218', NULL, 2010, '2026-12-12 17:09:18.100379'::timestamp);
SELECT setval(pg_get_serial_sequence('research_sources', 'id'), (SELECT MAX(id) FROM research_sources));

-- articles: 4 rows
INSERT INTO articles ("id", "title", "query", "summary", "content", "source", "source_url", "topic_id", "created_at") VALUES (1, 'Artificial Intelligence: From Foundations to Frontiers', 'Artificial Intelligence', NULL,  E'Artificial Intelligence: From Foundations to Frontiers

Artificial Intelligence (AI) is a rapidly evolving field that seeks to imbue machines with human‑like cognitive abilities.  Though the term “AI” has been used for decades, its meaning has shifted as research, computing power, and data availability have grown.  This article traces AI from its conceptual roots through its modern implementations, illustrating why the discipline matters and what its future may hold.

## 1. Foundations of AI  

### 1.1  Defining “Artificial Intelligence”  
At its core, AI is *the simulation of natural intelligence in machines that are programmed to learn and mimic the thought patterns of humans* [S1].  The field is interdisciplinary, drawing on computer science, psychology, linguistics, philosophy, neuroscience, and more [S4].  AI systems are often described as *intelligent agents*: devices that perceive their environment and take actions that maximize the probability of achieving a goal [S4].

### 1.2  Core Capabilities  
The defining traits of AI include:
- **Learning** – the ability to improve performance over time from data or experience.
- **Perception** – recognizing patterns in visual, auditory, or textual data.
- **Reasoning** – drawing conclusions and solving problems.
- **Decision‑making** – selecting actions that lead toward a desired outcome.

These capabilities are what separate “smart” software from rule‑based systems that merely follow pre‑written instructions.

## 2. Historical Milestones  

| Era | Milestone | Significance |
|-----|-----------|--------------|
| 1950s | Turing Test proposal | Established a benchmark for machine “intelligence” |
| 1956 | Dartmouth Conference | Birth of AI as a research discipline |
| 1960s–80s | Rule‑based expert systems | Demonstrated practical problem solving |
| 1990s | Statistical machine learning | Shift from symbolic to data‑driven methods |
| 2000s | Deep learning breakthroughs | Enabled high‑accuracy perception tasks |
| 2010s–present | Large‑scale AI applications | From autonomous driving to conversational agents |

Each wave built on previous insights, moving from symbolic reasoning to probabilistic models and finally to neural networks that can learn directly from raw data.

## 3. Machine Learning – The Engine of Modern AI  

Machine learning (ML) is the subset of AI that allows computers to learn from data instead of being explicitly programmed.  The core idea is to build *models*—mathematical functions that map input data to predictions or actions—by minimizing a *loss function* that quantifies prediction error.  In supervised learning, for example, we seek a function \\(f_{\\theta}\\) that maps an input vector \\(\\mathbf{x}\\) to an output \\(y\\) such that

\\[
\\min_{\\theta}\\;\\frac{1}{N}\\sum_{i=1}^{N}\\ell\\bigl(y_i, f_{\\theta}(\\mathbf{x}_i)\\bigr),
\\]

where \\(\\ell\\) measures the discrepancy between the predicted and true outputs [S5].  The parameters \\(\\theta\\) are adjusted by gradient‑based optimization (e.g., stochastic gradient descent).

### 3.1  Learning Paradigms  

| Paradigm | Data Labeling | Typical Algorithms |
|----------|---------------|---------------------|
| Supervised | Labeled pairs \\((\\mathbf{x}, y)\\) | Regression, classification, neural nets |
| Unsupervised | Unlabeled data | Clustering, dimensionality reduction |
| Reinforcement | Feedback via rewards | Policy gradients, Q‑learning |

Each paradigm suits different problem types—supervised learning excels at image classification, while reinforcement learning is key for sequential decision tasks like gaming or robotics.

## 4. Deep Learning – Neural Networks at Scale  

Deep learning (DL) extends ML by employing *deep neural networks*—layered architectures with many nonlinear transformations.  These models can automatically extract hierarchical features from raw data, dramatically improving performance on perception tasks.  DL underpins modern breakthroughs in computer vision, natural language processing, and speech recognition [S5].  Key techniques include:

- **Convolutional Neural Networks (CNNs)** for image and video analysis.
- **Recurrent Neural Networks (RNNs)** and **Transformers** for sequential data such as text and audio.
- **Generative Adversarial Networks (GANs)** for realistic image synthesis.

The scalability of DL relies on massive datasets and GPU‑accelerated computation, enabling models to learn from millions of examples.

## 5. Specialized AI Subfields  

### 5.1  Natural Language Processing (NLP)  
NLP focuses on enabling machines to understand and generate human language.  Recent advances, such as large language models (e.g., GPT‑style architectures), allow contextual text generation, translation, and dialogue systems that exhibit remarkable fluency.

### 5.2  Computer Vision  
Computer vision equips machines with the ability to interpret visual data.  Tasks range from object detection and segmentation to 3D reconstruction and image captioning, largely thanks to deep convolutional models.

### 5.3  Robotics and Autonomous Systems  
Integrating perception, planning, and control, AI drives autonomous vehicles, drones, and service robots.  Reinforcement learning and sensor fusion are central to decision making in dynamic environments.

## 6. Applications Across Domains  

| Domain | AI Contribution |
|--------|-----------------|
| Healthcare | Diagnostic imaging, personalized treatment plans, drug discovery |
| Finance | Fraud detection, algorithmic trading, risk assessment |
| Manufacturing | Predictive maintenance, quality control, supply‑chain optimization |
| Entertainment | Procedural content generation, recommendation engines |
| Public Sector | Smart city infrastructure, natural disaster response, citizen services |

These examples illustrate how AI not only automates repetitive tasks but also augments human decision making.

## 7. Ethical, Legal, and Societal Considerations  

As AI systems become more pervasive, questions about fairness, accountability, privacy, and job displacement gain prominence.  Key concerns include:

- **Bias and Discrimination** – Models can inherit or amplify biases present in training data.
- **Transparency** – Understanding why an AI made a particular decision is vital for trust and regulatory compliance.
- **Privacy** – Large datasets often contain sensitive personal information.
- **Safety** – Autonomous systems must avoid harm in uncertain scenarios.

Addressing these issues requires interdisciplinary collaboration among technologists, policymakers, ethicists, and affected communities.

## 8. Toward General Intelligence  

The ultimate ambition for many researchers is *Artificial General Intelligence* (AGI) – systems that can perform any intellectual task that a human can.  Current AI excels at narrow tasks but still falls short of the flexibility, common‑sense reasoning, and embodied learning that humans possess.  Progress toward AGI involves:

- Integrating multiple learning paradigms and modalities.
- Building models that can transfer knowledge across domains.
- Developing robust safety and interpretability mechanisms.

While AGI remains speculative, ongoing research in continual learning, meta‑learning, and neuromorphic computing moves the field closer to this vision.

## 9. Conclusion  

Artificial Intelligence, defined as the simulation of human intelligence in machines, has evolved from rule‑based expert systems to sophisticated data‑driven models that learn from experience.  Machine learning and its deep‑learning subset provide the computational machinery that powers today''s most impactful AI applications, from medical diagnostics to autonomous vehicles.  As AI continues to shape our world, understanding its foundations, capabilities, and limitations is essential for harnessing its benefits responsibly.

By tracing AI from conceptual roots through advanced architectures and applications, this article offers a comprehensive, research‑based overview that equips readers to appreciate both the promise and the challenges of the field.', NULL, NULL, 1, '2026-12-04 16:03:56.530697'::timestamp);
INSERT INTO articles ("id", "title", "query", "summary", "content", "source", "source_url", "topic_id", "created_at") VALUES (2, 'General Structure of Car Engines', 'GENERAL STRUCTURE OF CAR ENGINES', NULL, 'General Structure of Car Engines

## 1. Introduction

A car engine is the heart of a vehicle, converting chemical or electrical energy into mechanical work that propels the wheels.  Despite the dramatic changes in propulsion technologies over the past two centuries, the basic tasks performed by most modern automotive powertrains remain the same: intake, compression, power, and exhaust.  These four stages are the foundation for all engine designs, whether they are internal‑combustion, electric, or hybrid.  Understanding how these stages are physically realized in the engine block, head, and ancillary systems is essential for engineers, mechanics, and enthusiasts alike.

This article surveys the general structure of car engines, beginning with the historical emergence of internal‑combustion engines (ICEs), then exploring the component architecture and spatial layout that make a car run.  We will also discuss diagnostic techniques such as coherent anti‑Stokes Raman spectroscopy (CARS) for temperature measurement, digitized design platforms that streamline engine development, and the unique configurations of electric and hybrid powertrains.  Throughout, we will cite peer‑reviewed sources and industry references to ground our discussion in current research.

## 2. Historical Context and Evolution of Engine Types

The automotive industry’s journey started with steam engines, moved through the early gasoline and diesel ICEs, and now embraces battery‑electric and hybrid designs.  While steam and early internal‑combustion engines were bulky and inefficient, modern ICEs are compact, highly efficient, and engineered with advanced materials and precision manufacturing.

Recent analyses compare the structural aspects of different engine types, revealing how the layout and integration of power units evolve with technology [S2].  Key takeaways from these studies include:

| Engine Type | Core Structure | Typical Placement | Pros | Cons |
|-------------|----------------|-------------------|------|------|
| **Internal‑combustion (ICE)** | Cylinder block + head + valve train | Front‑mounted or transversely/longitudinally arranged | Proven technology, high energy density | Emissions, limited fuel flexibility |
| **Electric** | Motor, inverter, battery pack | Rear, front, or under‑floor | Zero tailpipe emissions, high torque | Energy density, weight |
| **Hybrid** | ICE + electric motor + battery | Combination of ICE and motor locations | Better fuel economy, reduced emissions | Complexity, higher cost |

These configurations reflect differing design priorities—efficiency, packaging, or emissions control—and influence the mechanical structure of the entire vehicle.

## 3. Core Architecture of an Internal‑Combustion Engine

### 3.1. Engine Block and Cylinder Head

The engine block (also called the cylinder block) houses the cylinders, pistons, crankshaft, and oil galleries.  It is typically cast from aluminum or cast‑iron alloys that balance strength, weight, and heat dissipation.  The upper portion, the cylinder head, contains the combustion chambers, valves, spark plugs, and cooling passages.  Together, the block and head form the **cylindrical manifold** that conducts gases in and out of the combustion chamber.

The structural integrity of the block and head must withstand high pressures (up to 200 bar in modern gasoline engines) and temperatures (often exceeding 400 °C) while allowing precise machining for bore, valve seat, and cam‑shaft guide surfaces [S6].

### 3.2. Pistons, Connecting Rods, and Crankshaft

- **Pistons** move reciprocally inside the cylinders, converting the expansion of hot gases into mechanical motion.  They are forged or cast aluminum with a steel or titanium rod bearing for durability.
- **Connecting rods** link each piston to the crankshaft.  Their torsional stiffness and mass influence the engine’s ability to rev smoothly.
- **Crankshaft** converts the linear motion of pistons into rotational motion that ultimately drives the wheels via the drivetrain.  The crankshaft’s main journals support the rotating assembly, while balancing shafts may be added to reduce vibration.

### 3.3. Valve Train and Timing Mechanism

The valve train controls the opening and closing of intake and exhaust valves, thereby regulating airflow and exhaust removal.  Key components include:

- **Camshaft(s)**: A cam profile dictates valve lift and duration.  Engines may have single or dual camshafts, located either inside (inline) or outside (V‑type) the engine block.
- **Valves**: Typically aluminum or titanium alloy for light weight and high temperature resistance.  Each valve has a seat in the head and a spring that returns it to the closed position.
- **Rocker arms, pushrods, or direct cam‑to‑valve** (in overhead cam engines) translate cam motion into valve movement.
- **Timing Chain or Belt**: Synchronizes the rotation of the crankshaft and camshaft(s).  Proper tension and alignment are critical to avoid “valve‑to‑piston” contact.

### 3.4. Fuel Delivery and Ignition Systems

Modern gasoline engines use fuel injectors that spray a fine mist of petrol directly into the intake manifold or combustion chamber, enabling precise fuel metering.  Diesel engines, on the other hand, rely on high‑pressure common‑rail injectors that deliver fuel directly into the cylinder at high temperatures to promote spontaneous combustion.

Ignition timing is controlled by the spark plug and the engine’s control unit.  Precise ignition timing improves power, fuel economy, and emissions control.

### 3.5. Cooling and Lubrication

- **Cooling System**: A water pump circulates coolant through passages in the block and head, absorbing heat from the combustion chambers and cylinders.  A radiator dissipates the heat to the atmosphere.
- **Lubrication System**: Engine oil is pumped through galleries to lubricate bearings, camshafts, and valve trains, reducing friction and wear.  A crankcase ventilation system removes combustion gases from the oil.

## 4. Engine Layout and Vehicle Integration

The placement of an engine within a vehicle—often referred to as the **layout**—impacts handling, packaging, and efficiency.  The most common layouts are:

- **Front‑Engine, Front‑Wheel Drive (FF)**: Engine mounted longitudinally at the front, driving the front wheels.  This layout is popular in small cars due to simplicity and packaging efficiency.
- **Front‑Engine, Rear‑Wheel Drive (FR)**: Longitudinal engine at the front, with a driveshaft transmitting torque to the rear wheels.  Offers better weight distribution and handling characteristics.
- **Transverse Front‑Engine, Front‑Wheel Drive (TF)**: Engine mounted sideways, allowing a shorter front track and increased trunk space—typical in modern sedans.
- **Mid‑Engine**: Engine placed behind the driver but ahead of the rear axle, providing excellent balance and performance but limiting interior space.

Layout decisions are driven by factors such as vehicle size, weight distribution, drivetrain cost, and intended performance characteristics.  The engine’s placement also influences the design of ancillary components such as the transmission, differential, and cooling system.

## 5. Advanced Diagnostic Techniques: Thermometry by CARS

Monitoring engine temperature in real time is vital for performance tuning and emissions control.  One sophisticated method is **coherent anti‑Stokes Raman spectroscopy (CARS)**, which measures temperature by observing Raman scattering from molecular nitrogen in the combustion chamber [S3].

CARS offers the advantage of *single‑pulse* measurements that can capture rapid temperature fluctuations across individual combustion cycles.  By fitting the measured spectra to known molecular parameters, temperatures can be inferred with an uncertainty of 50–100 K.  Though the technique remains primarily a research tool, its ability to probe temperatures at high pressure and temperature environments is invaluable for validating engine models and guiding design improvements.

## 6. Digitized Design Platforms for Engine Development

The complexity of modern engine design—integrating thermodynamics, fluid dynamics, materials science, and control systems—has driven the adoption of digitized design platforms.  One example is a parameterization system built on Pro/Toolkit within the Pro/Engineer environment, coupled with a VC++ translation layer [S4].

Such platforms enable:

1. **Rapid Prototyping**: Designers can adjust parameters (e.g., bore, stroke, valve lift) and instantly see the impact on engine geometry.
2. **Multiphysics Simulation**: Coupled CFD and thermal analyses predict airflow, combustion, and heat transfer, reducing physical prototyping cycles.
3. **Integration with Control Units**: The design can be linked to engine control software, allowing simulation of real‑world operation scenarios.

This digitized approach shortens development time, cuts costs, and improves the reliability of the final product.

## 7. Electric and Hybrid Engine Configurations

While ICEs remain the dominant power source, electric and hybrid systems have grown rapidly, driven by environmental regulations and consumer demand.

### 7.1. Pure Electric Vehicles (EVs)

An electric vehicle’s drivetrain comprises a **motor**, an **inverter**, and a **battery pack**.  The motor typically is a permanent‑magnet or induction design.  Inverter electronics convert DC from the battery into AC for the motor (or vice versa).  The battery pack is usually a lithium‑ion stack mounted in a low‑center‑of‑gravity location, such as under the floor or in the rear cargo area.

EVs often eschew traditional engine block architecture entirely, resulting in simpler mechanical systems but requiring robust thermal management for batteries and motors.

### 7.2. Hybrid Vehicles

Hybrid powertrains combine an ICE with one or more electric motors and a battery.  The key design challenge lies in the **power split**—determining when the ICE, motor, or both supply traction.  Hybrid architectures include:

- **Series hybrids**: The ICE runs a generator that charges the battery; the motor drives the wheels.
- **Parallel hybrids**: Both ICE and motor can drive the wheels simultaneously, often connected to the transmission via a planetary gear set.
- **Power‑split hybrids**: A combination of series and parallel, using a planetary gear set to split power between the motor and the ICE.

Hybrid vehicles also incorporate **regenerative braking** to recover kinetic energy, which is stored in the battery for later use.  These systems necessitate careful placement of the motor (often transaxial) and battery (typically near the rear axle or under the passenger seat) to maintain vehicle balance.

## 8. Maintenance and Repair Considerations

Engine design also impacts serviceability.', NULL, NULL, NULL, '2026-12-07 08:38:15.546978'::timestamp);
INSERT INTO articles ("id", "title", "query", "summary", "content", "source", "source_url", "topic_id", "created_at") VALUES (3, 'Here’s How Your Car Engine Works', 'Here’s How Your Car Engine Works', NULL,  E'Here’s How Your Car Engine Works

## Introduction

The heart of any modern car is its internal‑combustion engine.  For most passenger vehicles, a gasoline‑powered four‑stroke engine transforms the chemical energy stored in fuel into the mechanical work that turns the wheels.  While the basic idea—burning fuel to push a piston—has been known for over a century, the precise arrangement of components and the orchestration of their movements are the product of decades of engineering refinement.  This article walks through the engine’s anatomy and operation, explains how the system keeps itself cool, and touches on how engineers diagnose problems and are pushing the technology toward smarter, safer cars.

---

## 1. Internal‑Combustion Engine Basics

An internal‑combustion engine (ICE) burns a fuel‑air mixture inside a cylinder, creating a small but powerful explosion that pushes a piston.  The linear motion of the piston is converted into rotational motion by the crankshaft, which ultimately drives the car’s wheels or powers auxiliary components.  The ICE’s core components include:

| Component | Function | Location in the engine |
|-----------|----------|------------------------|
| **Cylinder** | Houses the piston and combustion chamber | Engine block |
| **Piston** | Moves up and down; receives force from combustion | Cylinder |
| **Crankshaft** | Converts piston linear motion into rotation | Engine block, connects to wheels |
| **Intake/Exhaust Valves** | Allow air/fuel into, and exhaust out of, the cylinder | Cylinder head |
| **Spark Plug** | Generates the spark that ignites the fuel‑air mix (gasoline engines) | Cylinder head, near the spark gap |

These parts work together in a cycle that repeats thousands of times per minute to deliver power.  The most common cycle in gasoline cars is the *four‑stroke (Otto) cycle*, named after Nikolaus Otto who first described it in 1867.  The four strokes are:

1. **Intake** – The intake valve opens as the piston descends, drawing in a mixture of air and gasoline.  
2. **Compression** – The piston rises, compressing the mixture, while the intake valve closes.  
3. **Power (Combustion)** – A spark from the spark plug ignites the mixture; the resulting explosion forces the piston downward.  
4. **Exhaust** – The exhaust valve opens and the piston ascends, expelling spent gases.

These four actions are illustrated in detail in source [S6].

---

## 2. Key Components and Their Roles

### 2.1 Pistons and Connecting Rods

The piston is a cylindrical metal block that slides within the cylinder.  Attached to its base is a connecting rod that links the piston to the crankshaft.  When the piston is pushed downward by combustion, the connecting rod forces the crankshaft to rotate.  The shape and mass of the piston, as well as the strength of the connecting rod, determine how much force can be applied to the crankshaft without causing failure.

### 2.2 Crankshaft

The crankshaft is a long, precisely balanced shaft that turns the linear motion of each piston into a continuous rotary motion.  Its geometry (the “crank radius” and offset of the crank throws) determines the piston’s acceleration profile and the torque delivered to the transmission.

### 2.3 Valves and Camshaft

Intake and exhaust valves open and close on a strict timetable that is controlled by the camshaft.  The camshaft’s lobes raise and lower the valve springs at the right moment, ensuring that each valve opens only when the piston is in the appropriate stroke.  Any mis‑timing can reduce power or cause damage.

### 2.4 Spark Plugs and Ignition Timing

Spark plugs sit just above the combustion chamber and produce a high‑voltage spark that initiates the fuel‑air mixture’s combustion.  The exact moment the spark fires—called *ignition timing*—is carefully controlled by the engine control unit (ECU) to match the piston’s position.  Incorrect timing can lead to “knocking” or loss of power.

---

## 3. Fuel Delivery and Combustion

Modern gasoline engines use one of two fuel‑delivery methods:

- **Carburetor** (rare in contemporary cars) mixes air and fuel in a mechanical chamber.  
- **Fuel injection** (the norm today) sprays fuel directly into the intake port or directly into the combustion chamber.  

Fuel injection offers finer control over the mixture, improving efficiency and reducing emissions.  The ECU adjusts injector pulse width and timing based on sensors such as the throttle position, engine temperature, and air‑mass flow.

---

## 4. Turning Combustion Energy into Mechanical Work

When the spark ignites the mixture, the rapid expansion of gases creates high pressure that pushes the piston down.  The work done by the piston on the crankshaft is the engine’s *mechanical power*.  In simple terms, the engine’s output power \\(P\\) can be approximated by

\\[
P = \\frac{W}{t},
\\]

where \\(W\\) is the work done during one piston stroke (force \\(\\times\\) distance) and \\(t\\) is the time over which it occurs.  While this equation hides the complex thermodynamics inside the cylinder, it captures the engine’s core function: converting chemical energy into usable work.

---

## 5. Cooling the Engine

Combustion inevitably produces heat—far more than the engine can dissipate by mechanical work alone.  Excess heat can warp pistons, damage seals, and ultimately cause engine failure.  The cooling system keeps the engine within safe operating temperatures through two primary mechanisms:

1. **Coolant (antifreeze) circulation** – A liquid mixture (usually water and ethylene glycol) absorbs heat from the engine block and carries it to the radiator.  
2. **Engine oil** – Although primarily a lubricant, oil also transfers heat away from moving parts and protects against metal‑to‑metal contact.

### 5.1 Thermostat

The thermostat regulates coolant flow by opening or closing a valve when the engine reaches a target temperature.  A defective thermostat can keep the coolant stagnant (leading to overheating) or allow coolant to flow even when the engine is cold (causing a low operating temperature).  The role of the thermostat is described in detail in source [S1].

### 5.2 Radiator and Fan

The radiator dissipates heat from the coolant to the surrounding air.  A fan—either electric or driven by engine speed—helps push air across the radiator fins, increasing heat transfer.  A malfunctioning radiator or fan prevents the coolant from cooling effectively, as noted in source [S1].

### 5.3 Water Pump

The water pump (sometimes called the coolant pump) circulates the coolant through the engine, radiator, and heater core.  If the pump fails, coolant stagnates and the engine can overheat rapidly.  Again, source [S1] outlines this component’s importance.

---

## 6. Diagnosing Engine Health

### 6.1 Exhaust Smoke Colors

The color of exhaust smoke is an immediate, visible diagnostic indicator.  Source [S3] outlines the common interpretations:

| Smoke Color | Likely Cause | Explanation |
|-------------|--------------|-------------|
| **White** | Condensation of water vapor or mild coolant leak | New engines or cold starts often emit white smoke that quickly dissipates. |
| **Blue** | Burning oil | Oil leakage into the combustion chamber or worn valve seals can produce blue smoke. |
| **Black** | Rich fuel mixture (too much fuel, insufficient air) | Indicates incomplete combustion, often due to a faulty fuel injector or clogged air filter. |

Persistent smoke of any color is a red flag that warrants a professional diagnostic check.

### 6.2 Overheating Symptoms

Beyond the cooling system failures mentioned earlier, other signs of overheating include a rising temperature gauge, steam from the radiator, or a burnt smell.  Regular maintenance—checking coolant level, inspecting hoses, and ensuring the thermostat functions correctly—helps prevent overheating.

---

## 7. Emerging Technologies in Modern Cars

### 7.1 Wireless AI and Driver Monitoring

While the engine’s core mechanics remain largely unchanged, modern vehicles increasingly embed sensors that capture data about occupants and driving conditions.  Source [S5] describes *wireless AI* systems that use Wi‑Fi channel state information to identify drivers, monitor heart rate, or detect if a child is left unattended.  These systems illustrate how the engine’s traditional role is being supplemented by data‑driven safety features.

### 7.2 Advanced Timing and Control

Although not the main focus of this article, modern engines also employ sophisticated *timing systems* to adjust valve and spark timing in real time for optimal performance and emissions control.  While source [S2] discusses timing system upgrades in accelerator contexts, the same principle—seamlessly integrating new timing control hardware without disrupting existing engine functions—applies to engine management systems.

---

## 8. Conclusion

A car’s engine is a marvel of mechanical engineering: a coordinated dance of pistons, valves, and ignition that turns the energy stored in fuel into the motion that powers everyday life.  Understanding its basic four‑stroke cycle, the roles of key components, and the importance of effective cooling provides the foundation for appreciating how modern vehicles operate.  Moreover, learning how to read exhaust smoke colors and diagnose overheating issues empowers drivers to maintain their engines and avoid costly repairs', NULL, NULL, NULL, '2026-12-07 08:41:44.303843'::timestamp);
INSERT INTO articles ("id", "title", "query", "summary", "content", "source", "source_url", "topic_id", "created_at") VALUES (4, 'Encyclopedia of Volcanoes: A Comprehensive Guide to Volcanic Science and Society', 'Encyclopedia of Volcanoes', NULL, 'Encyclopedia of Volcanoes: A Comprehensive Guide to Volcanic Science and Society

## Introduction to Volcanoes

Volcanoes are the Earth''s most dramatic expressions of interior heat. They form when molten rock—magma—saves the crust and rises to the surface, sometimes erupting explosively or effusively. Understanding volcanic activity requires knowledge of deep‑mantle processes, magma evolution, eruptive dynamics, and the impacts on air, water, land, and human societies. Although the basic concepts of volcanology are taught in introductory geology courses, the field’s breadth—from planetary volcanism to hazard mitigation—demands a resource that gathers the latest research in a single, authoritative volume.

## Why a Dedicated Encyclopedia Matters

The *Encyclopedia of Volcanoes* fills a unique niche. Unlike specialized monographs that focus on a single topic such as eruption dynamics or lava flows, this reference compiles contributions from nearly 100 world experts, covering every major theme in volcanology. The editors—Haraldur Sigurdsson, Bruce Houghton, Hazel Rymer, John Stix, and Steve McNutt—assembled a work that is both encyclopedic in scope and up‑to‑date with peer‑reviewed research, making it a “first and only reference work to cover all aspects of volcanology” [S2]. Its breadth and depth serve educators, students, professional scientists, and policy makers alike, providing a single source that transitions from basic science to societal implications.

## Editorial Vision and Structure

The encyclopedia is organized thematically around the core idea of the Earth’s “melting”—the processes that generate and transport magma from the mantle to the surface. Each chapter begins with an outline and concise definition, ensuring that readers—whether novices or specialists—can orient themselves quickly. The book’s 1,456 pages [S4] encompass 80 separate peer‑reviewed articles [S6] and a 3,000‑term glossary [S6], making it both a deep dive for experts and an accessible guide for newcomers.

Thematically, the encyclopedia covers nine interrelated aspects:

1. **Origin and Transport of Magma** – From mantle melting to ascent mechanics [S1].
2. **Composition of Magmas** – Geochemical signatures and volatile content [S1].
3. **Plumbing Systems** – Magma chambers and conduits beneath volcanoes [S1].
4. **Eruption Dynamics** – Effusive vs. explosive mechanisms, eruption styles [S1].
5. **Deposits and Hazards** – Pyroclastic flows, lahars, and ashfall [S1].
6. **Extraterrestrial Volcanism** – Lunar, planetary, and satellite volcanoes [S1].
7. **Human Interaction** – Geothermal energy, cultural significance, and disaster response [S2].
8. **Environmental Impact** – Ecological succession and biodiversity changes post‑eruption [S2].
9. **Socio‑Economic Aspects** – Mitigation strategies and policy implications [S2].

By structuring the content around the life cycle of magma, the encyclopedia provides a logical narrative that links deep‑earth processes to surface hazards and societal outcomes.

## Core Themes and Key Contributions

### Origin and Transport of Magma

The foundational chapters by H. Sigurdsson, B. Houghton, and others trace how mantle convection and subduction zones create partial melts that become magma. These sections detail the physical and thermodynamic properties of melts, the role of volatiles like water and CO₂, and how magma ascends through the lithosphere. Understanding these mechanisms is essential for predicting eruption styles and potential hazards.

### Composition and Volatiles

R. Jeanloz’s discussion of mantle composition and P.J. Wallace’s work on volatiles highlight how chemical variations influence magma viscosity, crystallization, and eruption explosivity. These chapters underscore why basaltic eruptions can be long‑lived and gentle, while silica‑rich magmas tend to explode violently.

### Pluming and Magma Chambers

B.D. Marsh’s review of magma reservoirs, and C. Carrigan’s treatment of sub‑shallow plumbing systems, illustrate how magma bodies evolve, degas, and interact with host rocks. These insights feed directly into risk assessment models for volcanic hazards.

### Eruption Dynamics

The encyclopedia distinguishes between effusive and explosive volcanism. G.P.L. Walker’s account of basaltic volcanoes explains the dynamics of fluid lava flows, whereas Cashman and colleagues describe magmatic fragmentation in explosive eruptions. The sections on phreatomagmatic and phreatic processes (M.M. Morrisey, B. Zimoriskis) expand the scope to interactions between magma and external water.

### Deposits, Hazards, and Plumes

From the formation of pyroclastic flows (C.J.N. Wilson) to the sedimentation of lahars (J.W. Vallance), the encyclopedia documents how eruptive products are transported and deposited. The inclusion of detailed accounts of volcanic plumes and their atmospheric interactions [S1] provides a bridge between geology and climatology.

### Extraterrestrial Volcanism

P.D. Spudis and L. Crumpler extend the discussion beyond Earth, presenting case studies of lunar mare volcanism, Io’s intense activity, and Venusian volcanoes. These chapters emphasize the universality of volcanic processes while highlighting planetary differences.

### Human Interface and Mitigation

S2’s overview of the encyclopedia’s later chapters explains how the book serves not only scientists but also decision makers. By integrating hazard assessment, historical case studies, and policy recommendations, the encyclopedia equips authorities with a knowledge base for disaster preparedness and mitigation.

## Notable Authors and Peer‑Reviewed Content

The encyclopedia’s credibility stems from its rigorous peer‑review process. Authors such as H. Rymer, J. Stix, and M. McNutt are leaders in their respective subfields, and their contributions cover the full spectrum of volcanology, from theoretical modeling to field observations. The editorial team’s insistence on original, peer‑reviewed articles ensures that readers receive the most current, vetted research.

## Impact on Science, Hazard Mitigation, and Society

Reviews of the second edition praise the encyclopedia as “the most important volcano book of the century” [S3] and note its comprehensive approach. The work’s integration of physical science with societal concerns—such as the health aspects of volcanic gases, the economic potential of geothermal resources, and the ecological recovery after eruptions—makes it a pivotal resource for interdisciplinary research and practical application.

For risk‑management agencies, the encyclopedia’s sections on eruption scales, hazard zones, and mitigation strategies translate complex volcanic behavior into actionable insights. Its online supplement, which includes additional multimedia, further enhances accessibility for non‑specialists.

## Conclusion

The *Encyclopedia of Volcanoes* represents a landmark synthesis of volcanic science, hazard analysis, and societal impact. By weaving together contributions from over 80 peer‑reviewed articles, it offers a single, authoritative reference that spans the depth of Earth’s interior to the farthest reaches of planetary volcanism. For anyone—from students and educators to policy makers and emergency planners—this encyclopedia provides both foundational knowledge and advanced insights into the powerful forces that shape our planet and influence human societies.', NULL, NULL, NULL, '2026-12-12 17:09:17.914662'::timestamp);
SELECT setval(pg_get_serial_sequence('articles', 'id'), (SELECT MAX(id) FROM articles));

-- article_sources: 54 rows
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 1, 'S1');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 2, 'S2');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 3, 'S3');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 4, 'S4');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 5, 'S5');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 6, 'S6');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 7, 'S7');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 8, 'S8');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 9, 'S9');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (1, 10, 'S10');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 11, 'S1');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 12, 'S2');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 13, 'S3');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 14, 'S4');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 15, 'S5');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 16, 'S6');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 17, 'S7');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 18, 'S8');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 19, 'S9');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 20, 'S10');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 21, 'S11');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 22, 'S12');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 23, 'S13');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 24, 'S14');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (2, 25, 'S15');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 26, 'S1');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 27, 'S2');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 28, 'S3');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 29, 'S4');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 30, 'S5');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 31, 'S6');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 32, 'S7');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 33, 'S8');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 34, 'S9');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 35, 'S10');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 36, 'S11');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 37, 'S12');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 38, 'S13');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 39, 'S14');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (3, 40, 'S15');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 41, 'S1');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 42, 'S2');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 43, 'S3');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 44, 'S4');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 45, 'S5');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 46, 'S6');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 47, 'S7');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 48, 'S8');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 49, 'S9');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 50, 'S10');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 51, 'S11');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 52, 'S12');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 53, 'S13');
INSERT INTO article_sources ("article_id", "source_id", "citation_label") VALUES (4, 54, 'S14');

COMMIT;
