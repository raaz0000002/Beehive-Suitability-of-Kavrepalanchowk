"""OpenAlex search log, run 8 December 2026 (https://api.openalex.org/works, filter title_and_abstract.search).
Each record: (year, doi or title when no DOI). Transcribed from the API responses (select=doi,title,publication_year)."""
SEARCH_DATE = "2026-12-08"
QUERIES = {
 "Q1": ("(apiary OR apiaries OR beekeeping OR apiculture) AND suitability", 187),
 "Q2": ('(apiary OR apiaries OR beekeeping OR apiculture) AND "site selection"', 26),
 "Q3": ("(apiary OR apiaries OR beekeeping OR apiculture) AND GIS", 115),
 "Q4": ('(honeybee OR "honey bee" OR beehive) AND suitability AND (GIS OR AHP)', 18),
 "Q5": ("(arıcılık OR apicultura OR apícola) AND (AHP OR CBS OR SIG)", 46),
}
R = {}
R["Q1"] = """2025|10.1016/j.ecoinf.2025.103015
2022|10.26650/jgeog2022-894419
2024|t:Detection Of Apiary Sites From Remote Imagery
2020|10.1080/00218839.2020.1718341
2015|t:Feasibility study of an investment business plan for the establishment of an apiary
2020|10.2478/jas-2020-0011
2019|10.1038/s41598-019-41281-3
2023|10.1016/j.apgeog.2023.102951
2015|10.17700/jai.2015.6.2.189
2020|10.1007/s13592-020-00736-7
2017|10.1016/j.sjbs.2017.01.062
2026|10.5281/zenodo.24333990
2011|10.1007/978-94-007-0671-2_13
2025|10.1108/ijccsm-10-2024-0191
2026|10.5194/egusphere-egu26-16057
2011|t:An Approach for Rangeland Suitability Analysis to Apiculture Planning in Gharah Aghach Region, Isfahan-Iran
2010|t:THE CLASSIFICATION OF LAR RANGELAND SUITABILITY FOR APICULTURE BY GEOGRAPHIC INFORMATION SYSTEM (GIS)
2024|10.3390/insects15020091
2012|10.5897/ajar10.1037
2024|10.1016/j.ecoinf.2024.102530
2025|10.56578/cis130208
2017|10.5194/isprs-annals-iv-4-w4-345-2017
2026|10.62430/rtb20262412147
2010|10.3923/rjasci.2010.242.253
2025|10.1007/s41748-025-00860-3
2026|10.3390/biology15232167
2014|t:A STUDY OF RANGE SUITABILITY MODEL FOR APICULTURE BY USING GIS (CASE STUDY: TALEGHAN RANGELANDS)
2008|t:Apicultural Site Zonation Using GIS and Multi-Criteria Decision Analysis
2018|t:Study on spatial suitability and economic evaluation of beekeeping in Arasbaran region and beekeepers problems
2019|10.13023/etd.2019.098
1967|t:Some Aspects of Apiculture in Minnesota
2025|t:Multicriteria analysis applied to beekeeping : indicators of bioeconomic suitability and sustainability in the Pampa Biome
2025|10.1016/j.ecoinf.2025.103296
2026|10.5281/zenodo.23490044
2025|10.1016/j.ecoinf.2025.103082
2015|t:Evaluating range plant species suitability for apiculture (Case study: rangeland Sarab Sefid, Boroujerd, Lorestan)
2025|10.55627/pbulletin.004.01.1339
2026|10.1016/j.ecolmodel.2026.111776
2024|10.56557/jobari/2024/v30i18589
2020|10.2478/jas-2020-0020
2018|10.19080/jdvs.2018.08.555743
2016|t:GIS-based optimal localisation of beekeeping in rural Kenya
2022|t:Apiculture and biodiversity of honey plants of Montenegro - Potential for agroforestry practice
2023|10.55446/ije.2023.1165
2026|10.5281/zenodo.24199037
2014|t:Preference and Suitability of Nigerian Grown Gmelina arborea Linn. Roxb. and Vitex doniana Sweet Woods for Beekeeping in Imeko, Nigeria
2016|10.1073/pnas.1603481113
2007|t:Locating Suitable Zones for Beekeeping in Selangor Malaysia.
2026|10.31467/uluaricilik.1912124
2017|10.25255/jss.2017.6.3.518.531
2018|10.53989/bu.ge.v7i2.7
2018|t:Mapping Mine Reclamation Areas to Introduce Beekeeping Programs
2025|10.3390/ijgi14020047
2026|10.1145/3803833.3803841
2026|10.17605/osf.io/fxsak
2024|10.3390/insects15070546
2025|10.56557/jafsat/2025/v12i49713
2022|10.47191/ijmra/v5-i2-05
2021|10.3390/insects13010031
2025|10.3390/app15052431
2024|10.3390/microorganisms12061249
2008|t:Effectiveness and Impact of Interactive Electronic Media on Knowledge Grain: Beekeeping
2023|10.3390/land12101900
2020|10.1371/journal.pone.0232313
2023|10.1080/23311932.2023.2292370
2007|10.1080/00218839.2007.11101389
2007|10.3832/efor0432-0040095
2025|10.1371/journal.pone.0335784
2023|10.37284/eajenr.6.1.1313
2022|10.22146/jik.v16i2.3908
2016|10.1515/jas-2016-0025
2026|10.1163/23524588-bja10431
2014|10.1371/journal.pone.0099268
2023|10.6084/m9.figshare.24847428
2013|t:A Suitability Map for Keeping Honey Bees Under Harsh Environmental Conditions Using Geographical Information System
2021|10.1371/journal.pone.0251572
2012|t:Use of extract of bark of silver fir (Abies alba Mill.) for preparing of beekeeping products
2024|10.1016/j.jenvman.2024.123783
2016|10.29244/j-siltrop.7.3.s50-s57
2024|10.5958/2231-6736.2024.00238.1
2026|10.26240/heal.ntua.31129
2025|10.1080/0005772x.2025.2532228
2024|10.1002/ece3.11300
2026|10.1007/s11356-026-37614-1
2025|10.1007/s11694-025-03765-x
2025|10.1007/s10841-025-00660-0
2026|10.3390/microorganisms14030694
2012|10.1007/s13592-011-0097-6
2020|10.11648/j.ijae.20200505.16
2026|10.22541/authorea.15004840/v1
2025|10.4314/jagst.v23i5.6
2026|10.3390/su18126162
2018|10.1073/pnas.1800057115
2025|t:Utilization of Arduino to study honey production as a function of temperature
2021|10.21608/jppp.2021.205742
2017|t:Quality of honey depending on processing technology
2021|10.1038/s41598-021-81051-8
2022|10.3390/foods11101446
1962|10.1080/0005772x.1962.11096931
2021|10.11158/saa.26.6.13
2024|10.53083/1996-4277-2024-241-11-40-47
2025|t:CBS Tabanlı AHP yöntemi kullanılarak Ardahan ilinde arıcılık potansiyeli taşıyan alanların belirlenmesi
2018|10.1186/s13568-018-0655-7
2025|t:Honeybee Ontologies in the Aegean Bronze Age
2009|10.1080/10408340903001250
2020|10.21608/zjar.2020.94488
2017|10.7764/rcia.v44i2.1712
2025|10.25140/2411-5363-2025-3(41)-364-371
2012|10.2192/ursus-d-11-00031.1
2019|10.22111/gdij.2019.4586
2023|10.3390/foods12122312
2019|10.1080/00218839.2019.1644938
2019|10.1002/ece3.5544
2026|10.1007/s10493-026-01194-z
2016|10.1088/0022-3727/49/37/374002
2023|10.35206/jan.1374180
2022|10.17519/apiculture.2022.06.37.2.151
2019|10.1371/journal.pone.0212631
2015|10.1016/j.rse.2015.06.006
2021|10.1093/jisesa/ieab052
2020|t:An ecological risk assessment of the establishment of the asian giant hornet (vespa mandarinia) in the pacific northwest
2016|t:Význam včelařství a podmínky pro jeho rozvoj v regionu
2019|10.1088/1755-1315/399/1/012046
2005|10.1007/s10592-005-9007-7
2024|10.3390/environments11080161
2003|t:Контроль екологічної чистоти меду із медозборів Кіровоградщини
2023|t:Remote Sensing As A Tool For Conservation: Honey bees, Forage And Distribution
2026|t:XORAZM VILOYATIDA ASALARICHILIK OZIQA BAZASI VA AGRO KIMYOVIY XAVF OMILLARINI GEOINFORMATSION MODELLASHTIRISH
2014|10.1201/b16453-11
2013|t:Identifying possible regions for using modified beehives in Saudi Arabia using a geographical information system (GIS)
1981|10.1080/00218839.1981.11100498
2011|10.1016/j.biocon.2011.04.009
2014|t:EVALUASI MULTI-KRITERIA UNTUK KESESUAIAN LAHAN BUDIDAYA LEBAH MADU DI KABUPATEN CIANJUR
2020|10.1186/s13717-020-00247-4
2018|10.54207/bsmps2000-2018-864kxh
2026|10.1111/jen.70102
2024|10.37284/eajab.7.2.2437
2011|t:Drone brood removal : a tool for managing varroa destructor in apis mellifera colonies in Hawaii
2022|10.3390/insects13050484
2025|10.1127/zgpi/2025/0006
2008|t:SHORT COMMUNICATION CLASSIFICATION OF LAND MAPPING UNITS BASED ON SOILS AN HYDROLOGICAL CHARACTERISTICS OF CO DO DISTRICT, CAN THO CITY.
2022|10.13140/rg.2.2.35927.75684
2026|10.3389/finsc.2026.2014558
2025|10.71454/pa.004.05.0266
2018|10.1080/00218839.2018.1494914
2026|t:Development of a Molecular Tool to Detect Mutations Associated with Varroa destructor Resistance to Pyrethroids
2018|10.30910/turkjans.448340
2010|10.1080/10875549.2010.494953
2022|10.36508/rsatu.2022.47.50.006
2022|10.51963/jers.v24i1.2011
2026|10.1016/j.nexres.2026.101779
2023|10.48550/arxiv.2304.01215
2025|10.32645/13906925.1337
2025|10.24252/instek.v10i1.52850
2014|t:Estudo Bioquímico de Qualidade do Mel de Abelha Comercializado no Municipio de Caraúbas - RN
2026|t:TÜRKİYE'DE BAL ARILARININ POTANSİYEL DAĞILIMININ MODELLENMESİ VE TEKNOLOJİK ÇÖZÜMLERİN ETİK AÇIDAN DEĞERLENDİRİLMESİ
2023|t:Kvalita vody mokřadu Habřina u Rajhradic
2021|10.1007/s42690-021-00508-5
2011|10.22004/ag.econ.210890
2015|10.17519/apiculture.2015.11.30.4.349
2026|10.5285/91ba4d30-48ae-41db-8ab0-997a03f8378b
2023|10.3390/land12020430
2021|t:การพัฒนาหลักสูตรการเรียนรู้ของศูนย์การเรียนรู้เชียงแสน มหาวิทยาลัยราชภัฏเชียงราย
2024|10.3390/biology13060444
2026|10.9787/kjbs.2026.58.1.71
2023|10.17159/wsa/2023.v49.i1.3943
2025|10.1016/j.biteb.2025.102428
2026|10.1093/aesa/saag008
2026|10.5281/zenodo.24806643
2022|10.1016/j.ecoenv.2022.114472
2018|10.18782/2320-7051.7042
2026|10.1038/s41598-026-46817-y
2026|10.1007/s43621-026-04875-2
2013|10.1016/j.jep.2013.03.031
2025|10.3390/insects16030289
2025|t:Integrated analysis of pollen and volatile compounds to trace Calabrian honey floral origin: insights into floristic diversity
2026|10.1002/ece3.73842
2026|10.1007/s43538-026-00783-1
2025|t:Expansion of Sunflower Areas in Paddy Fallows
2024|t:EXPLORING HONEYBEE FORAGING PATTERNS AND MELISSOPALYNOLOGY AS INDICATORS OF ENVIRONMENTAL DIVERSITY: A COMPARATIVE STUDY IN ITALY AND BOLIVIA
2026|10.37000/abbsl.2026.118.04
2018|10.13130/2283-3927/10065
2026|10.1038/s41598-026-61508-4
2026|10.1016/j.carpta.2026.101219
2018|10.1016/s2095-3119(17)61840-9
2020|t:Understanding the role and impact of introduced honey bees in a submontane indigenous forest ecosystem
2022|t:Re-thinking management approaches in complex agroecosystems: relationships between the fungus Aspergillus flavus and two insects of economic importance"""
R["Q2"] = """2020|10.14681/apcrs.2020.0002
2025|10.1108/ijccsm-10-2024-0191
2026|10.5194/egusphere-egu26-16057
2020|10.1080/00218839.2020.1718341
2019|10.13023/etd.2019.098
2000|10.53055/icimod.349
2018|t:Mapping Mine Reclamation Areas to Introduce Beekeeping Programs
2026|10.1007/s44274-026-01142-z
2026|10.3126/nepjas.v30i1.89124
2022|10.1080/23311932.2022.2079209
2024|10.3390/biology13060444
2026|10.26240/heal.ntua.31129
2016|10.1073/pnas.1603481113
2016|10.1016/j.agee.2016.05.030
2026|t:ОСОБЕННОСТИ ЗЕМЛЕУСТРОЙСТВА ПЧЕЛОВОДЧЕСКИХ ХОЗЯЙСТВ НА ПРИМЕРЕ ПЧЕЛОПАРКА «ЛИПКИ» ВАЛУЙСКОГО РАЙОНА БЕЛГОРОДСКОЙ ОБЛАСТИ
2026|10.5958/0976-4755.2026.00166.5
2024|10.1007/s11356-024-33982-8
2002|t:Ufugajo nyuki : Mwongozo kwa Mfugaji Mpya
2025|10.1109/icac69156.2025.11361490
2025|t:CBS Tabanlı AHP yöntemi kullanılarak Ardahan ilinde arıcılık potansiyeli taşıyan alanların belirlenmesi
2026|10.33545/26174693.2026.v10.i9sr.10029
2016|10.1016/j.sjbs.2016.05.002
2010|10.11606/d.8.2010.tde-02022010-144613
2025|10.1016/j.jclepro.2025.146043
2013|t:ASSESSMENT OF DEARTH PERIODS FOR HONEY BEES (APIS MELLIFERA) IN GWALIOR (M.P.), INDIA
1980|t:Homesite selection by Italian honey bee swarms, Apis mellifera ligustica (Hymenoptera: Apidae)."""
R["Q3"] = """2019|10.1145/3323716.3323726
2020|10.14681/apcrs.2020.0002
2026|10.59476/mtt2026.v2i22.785
2025|10.1108/ijccsm-10-2024-0191
2008|t:Apicultural Site Zonation Using GIS and Multi-Criteria Decision Analysis
2016|t:GIS-based optimal localisation of beekeeping in rural Kenya
2022|10.21324/dacd.1009499
2019|10.13023/etd.2019.098
2023|10.1016/j.apgeog.2023.102951
2014|10.1590/0001-3765201420130278
2019|10.7717/peerj.6393
2023|10.30574/msarr.2023.8.1.0073
2022|10.26650/jgeog2022-894419
2017|10.1016/j.sjbs.2017.01.062
2026|10.5281/zenodo.24322277
2014|t:GIS based analysis to support the beekeeping planning
2011|10.1007/978-94-007-0671-2_13
2023|10.3390/agriculture13030669
2010|t:THE CLASSIFICATION OF LAR RANGELAND SUITABILITY FOR APICULTURE BY GEOGRAPHIC INFORMATION SYSTEM (GIS)
2019|10.1093/jee/toz002
2010|10.3923/rjasci.2010.242.253
2019|10.2478/jas-2019-0015
2014|t:A STUDY OF RANGE SUITABILITY MODEL FOR APICULTURE BY USING GIS (CASE STUDY: TALEGHAN RANGELANDS)
1998|t:Presentation of a Hessian beekeeping land-register by the use of geographical information system (GIS)
2020|t:THE USE OF SMART APICULTURE MANAGEMENT SYSTEM: REVIEW PAPER
2004|t:Use of GIS in the management of apiculture: preliminary note [Geographic Information System; Friuli-Venezia Giulia]
2025|10.55627/pbulletin.004.01.1339
2015|t:Application of GIS in potential beekeeping assessment: Case study of Montesinho Natural Park (Portugal)
2024|10.56557/jobari/2024/v30i18589
2013|10.14355/ijrsa.2013.0304.01
2015|10.17700/jai.2015.6.2.189
2007|t:Locating Suitable Zones for Beekeeping in Selangor Malaysia.
2026|10.5281/zenodo.24199037
2018|10.53989/bu.ge.v7i2.7
2019|10.1109/rpic.2019.8882180
2020|10.1007/s13592-020-00736-7
2025|10.3390/ijgi14020047
2024|10.3390/insects15020091
2011|t:An Approach for Rangeland Suitability Analysis to Apiculture Planning in Gharah Aghach Region, Isfahan-Iran
1999|10.33915/etd.10385
2012|10.5897/ajar10.1037
2016|t:Spatial multicriteria decision analysis to potential beekeeping assessment. Case study: Montesinho Natural Park (Portugal)
2025|10.1007/s41748-025-00860-3
2026|10.5281/zenodo.23490044
2020|10.31467/uluaricilik.684608
2023|10.1111/1477-8947.12274
2017|10.5194/isprs-annals-iv-4-w4-345-2017
2025|10.1371/journal.pone.0335784
2023|10.31467/uluaricilik.1358531
2008|10.1016/j.compag.2008.07.001
2020|10.2478/rtuect-2020-0006
2011|t:Stakeholders' diverging interests and emerging resource use conflicts in apiculture in west Usambara mountains, Tanzania
2023|10.1016/j.ecoinf.2023.102362
2025|10.1016/j.ecoinf.2025.103082
2020|10.2478/jas-2020-0020
2026|t:GIS TEXNOLOGIYALARI ASOSIDA ASALARI UYALARINI HUDUDIY JOYLASHTIRISH ISTIQBOLLARI
2026|10.5141/jee.26.043
2024|10.31797/vetbio.1403373
2013|10.4314/jasem.v17i3.9
2023|10.17519/apiculture.2023.11.38.4.325
2013|t:Identifying possible regions for using modified beehives in Saudi Arabia using a geographical information system (GIS)
2026|10.1080/14888386.2026.2680640
2026|10.3390/su18126162
2017|10.1016/j.sjbs.2017.01.009
2007|t:Development of an experimental geographic information system for bee-keeping in the Marche region of Italy.
2011|t:Indicador de Desempenho Apícola para Qualificação da Apicultura no Estado do Rio de Janeiro
2019|10.1007/s10666-019-09682-w
2007|10.3832/efor0432-0040095
2018|10.1093/ee/nvy023
2022|10.37867/te140178
2019|t:La mappatura degli apiari in regione lombardia
2013|t:A Suitability Map for Keeping Honey Bees Under Harsh Environmental Conditions Using Geographical Information System
2025|t:CBS Tabanlı AHP yöntemi kullanılarak Ardahan ilinde arıcılık potansiyeli taşıyan alanların belirlenmesi
2010|t:Characterization of honey sources by geographical information system
2013|t:Geospatial Analysis of Wisconsin Honey Bee Hives
2026|10.1016/j.foohum.2026.101665
2002|10.1016/s0957-4174(02)00080-5
2026|10.3390/insects17060566
2017|10.7764/rcia.v44i2.1712
2010|t:Mapeamento e Caracterização Ambiental das Áreas Apícolas dos Municípios de Mucajaí e Cantá do Estado de Roraima
2010|10.11606/d.8.2010.tde-02022010-144613
2020|10.29003/m1821.978-5-317-06529-4/278-284
2021|t:Картографирование медоносных угодий европейской части России
2021|t:DETERMINATION OF THE HONEY PRODUCTION AREAS WITHIN LAND USE TYPES: A CASE STUDY TERCAN, TURKEY
2014|t:EVALUASI MULTI-KRITERIA UNTUK KESESUAIAN LAHAN BUDIDAYA LEBAH MADU DI KABUPATEN CIANJUR
2023|t:Remote Sensing As A Tool For Conservation: Honey bees, Forage And Distribution
2026|10.37547/tajabe/volume08issue03-08
2019|10.29228/turkishstudies.25889
2026|10.1007/s00267-026-02405-4
2001|10.1046/j.1365-2699.2001.00583.x
2021|10.21608/jppp.2021.198240
2026|10.25258/ijddt.16.80s.232
2018|10.30910/turkjans.448340
2008|t:SHORT COMMUNICATION CLASSIFICATION OF LAND MAPPING UNITS BASED ON SOILS AN HYDROLOGICAL CHARACTERISTICS OF CO DO DISTRICT, CAN THO CITY.
2026|10.35580/jan.v5i1.84877
2025|10.15294/ijc.v14i1.16225
2016|10.17519/apiculture.2016.06.31.2.157
2025|10.1007/978-3-031-82311-4_12
2021|10.1016/j.scitotenv.2021.149183
2021|10.1007/978-3-030-82222-4_3
2016|t:Evaluate the Climate Calendar of Beekeepers in West Azerbaijan Province Based on Thermal Conditions
2017|t:ASSESSMENT OF THE ROAD IMPACTS ON CONIFEROUS SPECIES WITHIN THE ROAD-EFFECT ZONE USING NDVI ANALYSIS APPROACH
2025|10.1038/s41598-025-17611-z
2012|10.13087/kosert.2012.15.4.041
2026|10.5281/zenodo.22807862
2019|10.14299/ijser.2019.01.05
2026|10.37284/eajenr.9.3.5286
2025|10.12692/jbes/27.4.32-40
2009|t:Assessment of change in smallholder farmers' livelihoods due to land degradation in Ludewa district, Tanzania
2017|10.47672/ajes.233
2011|t:ROLE OF ICT IN RURAL EMPOWERMENT
2026|10.34736/fnc.2026.134.3.009.110-117
2026|10.32347/2411-4049.2026.1.95-109
2012|t:Bigadiç ve Sındırgı'da Hayvancılık Ekonomisi
2025|10.25128/2078-2357.25.3.3"""
R["Q4"] = """2023|10.1016/j.apgeog.2023.102951
2013|t:A Suitability Map for Keeping Honey Bees Under Harsh Environmental Conditions Using Geographical Information System
2024|10.56557/jobari/2024/v30i18589
2021|10.4001/003.029.0405
2021|10.1016/j.sjbs.2021.06.012
2017|10.1016/j.sjbs.2017.01.062
2013|t:Identifying possible regions for using modified beehives in Saudi Arabia using a geographical information system (GIS)
2023|t:Remote Sensing As A Tool For Conservation: Honey bees, Forage And Distribution
2020|t:Applying Geographic Information Systems to the Study of Honey Bee Diseases and Pests
2025|10.55627/pbulletin.004.01.1339
2025|t:CBS Tabanlı AHP yöntemi kullanılarak Ardahan ilinde arıcılık potansiyeli taşıyan alanların belirlenmesi
2025|10.5194/egusphere-egu24-20020
2019|10.13023/etd.2019.098
2007|t:Locating Suitable Zones for Beekeeping in Selangor Malaysia.
2025|10.3390/ijgi14020047
2024|10.21608/eajbsa.2024.393959
2014|t:EVALUASI MULTI-KRITERIA UNTUK KESESUAIAN LAHAN BUDIDAYA LEBAH MADU DI KABUPATEN CIANJUR
2026|10.5194/egusphere-egu26-15968"""
R["Q5"] = """2025|t:CBS Tabanlı AHP yöntemi kullanılarak Ardahan ilinde arıcılık potansiyeli taşıyan alanların belirlenmesi
2024|10.31467/uluaricilik.1355161
2014|t:Ordenamento apícola com recurso a metodologias SIG
2012|t:Desenvolvimento de metodologia SIG para ordenamento apícola
2013|t:Desenvolvimento de uma metodologia SIG para ordenamento apícola
2013|t:Importância do ordenamento apícola com recurso a metodologias SIG
2010|t:Apicultura assistida por um sistema de informações geográficas (SIG)
2019|t:Coğrafi Bilgi Sistemleri ile Uygun Arıcılık Yerlerinin Belirlenmesi
2023|10.31467/uluaricilik.1245078
2025|10.31467/uluaricilik.1797206
2019|t:Sustentabilidade apícola no semiárido brasileiro: desempenho favorável de sistemas apícolas migratórios em
2016|t:Evaluación mullticriterio en SIG del potencial de explotación apícola. Estudio de caso: área controlada
2013|t:Implantación de un SG Ambiental en una Explotación Apícola
2024|10.30972/agr.357782
2011|t:Aplicação de um sistema de informações geográficas SIG) no estudo da apicultura na região oeste do Paraná
2014|10.21071/az.v63i244.517
2026|10.5281/zenodo.20350940
2026|t:Mapeamento de Recursos Florais da Caatinga por Geotecnologias para Planejamento Sustentável da Apicultura
2018|t:Análisis ecogeográfico de distribución y percepción del riesgo de la exposición al cultivo de maíz transgénico
2025|10.22319/rmcp.v16i4.6763
2020|10.24012/dumf.532983
2026|10.62430/rtb20262412147
2013|t:Dinâmica no uso da terra de 1991 a 2010 da região semiárida do estado do Piauí: cajucultura e apicultura
2010|t:Mapeamento e Caracterização Ambiental das Áreas Apícolas dos Municípios de Mucajaí e Cantá do Estado de Roraima
2025|t:Aptitud de la región Amazonas para el desarrollo de apicultura y su distribución futura bajo escenarios
2009|10.1007/s10482-009-9399-3
2020|t:Sistema de información geográfica para la gestión de las explotaciones apícolas de la provincia de León
2014|t:Fortalecimiento del vínculo de cooperación entre la cadena productiva de las abejas y la apicultura
2017|t:Análise do Processo Produtivo de Mel do Estado da Paraíba
2019|t:Beekeeping sustainability in brazilian semiarid: favorable performance of migratory beekeeping systems.
2011|t:Performance Indicator for Beekeeping Qualification in the State of Rio de Janeiro
2024|t:BEEKEEPING ACTIVITIES IN TURKEY AND THE IMPORTANCE OF FEEDING
2018|10.1099/ijsem.0.002829
2013|10.1099/ijs.0.055897-0
2019|10.17474/artvinofd.486880
2019|t:Viabilidade econômica da produção de mel: análise comparativa entre duas espécies de abelhas
2017|t:Problemas na cadeia produtiva de mel do Estado da Paraíba
2012|10.1099/ijs.0.039479-0
2016|10.18378/rvads.v11i2.4274
2024|10.32003/igge.1482830
2016|t:Identificação e hierarquização dos principais problemas existentes na produção de mel de abelha no Estado da Paraíba
2024|10.1099/ijsem.0.006270
2018|10.19136/era.a5n14.1459
2017|t:Huracanes que afectaron a la Isla de la Juventud. Cronología desde 1791 a 2015
2011|t:Çanakkale tarımı sempozyumu (dünü, bugünü ve geleceği) : bildiriler kitabı
2009|10.34632/povoseculturas.2009.8668"""


def records():
    out = []
    for q, txt in R.items():
        for line in txt.strip().splitlines():
            y, k = line.split("|", 1)
            out.append((q, int(y), k.strip().lower().rstrip(".")))
    return out


if __name__ == "__main__":
    recs = records()
    for q, (s, n) in QUERIES.items():
        got = sum(1 for r in recs if r[0] == q)
        print(q, "reported", n, "transcribed", got)
    uniq = {}
    for q, y, k in recs:
        uniq.setdefault(k, (y, q))
    print("total records", len(recs), "unique", len(uniq), "duplicates", len(recs) - len(uniq))
