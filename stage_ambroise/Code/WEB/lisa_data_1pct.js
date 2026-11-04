// Données LISA égal 1% — KNN k=5 — 9999 permutations — SEED=42
// Généré automatiquement — Ne pas modifier manuellement

const LISA_DATA_1PCT = {
  "metadata": {
    "description": "LISA - OppChoVec_Egal_0_10 - seuil 1% - KNN k=5 - 9999 permutations",
    "variable": "OppChoVec_Egal_0_10",
    "poids": {
      "type": "egal",
      "pk": [
        1,
        1,
        1
      ]
    },
    "methode": "Moran Local - KNN k=5 - row-standardized",
    "permutations": 9999,
    "seed": 42,
    "moran_global_I": 0.38148742901868016,
    "moran_global_p": 0.001,
    "seuil_significativite": 0.01,
    "nb_communes": 360,
    "nb_significatives": 37,
    "pourcent_significatives": 10.277777777777777
  },
  "statistiques": {
    "HH (High-High)": 15,
    "LL (Low-Low)": 17,
    "HL (High-Low)": 2,
    "LH (Low-High)": 3,
    "Non significatif": 323
  },
  "clusters": {
    "Cristinacce": {
      "cluster": "Non significatif",
      "lisa_I": 0.033589111799526006,
      "p_value": 0.2895,
      "significatif": false,
      "oppchovec": 4.828070750708843
    },
    "Bastelica": {
      "cluster": "Non significatif",
      "lisa_I": -0.5324043161009238,
      "p_value": 0.102,
      "significatif": false,
      "oppchovec": 3.633195727920053
    },
    "Quenza": {
      "cluster": "Non significatif",
      "lisa_I": 0.8084857481732178,
      "p_value": 0.0157,
      "significatif": false,
      "oppchovec": 3.7073340995483326
    },
    "Chiatra": {
      "cluster": "Non significatif",
      "lisa_I": -0.06062532692765068,
      "p_value": 0.4399,
      "significatif": false,
      "oppchovec": 6.334672473696241
    },
    "Ogliastro": {
      "cluster": "Non significatif",
      "lisa_I": 0.03496286304888722,
      "p_value": 0.4152,
      "significatif": false,
      "oppchovec": 4.466414947628639
    },
    "Frasseto": {
      "cluster": "Non significatif",
      "lisa_I": -0.7751787895963074,
      "p_value": 0.0321,
      "significatif": false,
      "oppchovec": 6.507683599116662
    },
    "Serriera": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.465613647252383,
      "p_value": 0.0092,
      "significatif": true,
      "oppchovec": 2.8306722572634486
    },
    "Valle-di-Mezzana": {
      "cluster": "HH (High-High)",
      "lisa_I": 1.1111720905733928,
      "p_value": 0.0033,
      "significatif": true,
      "oppchovec": 6.381293197599898
    },
    "Lozzi": {
      "cluster": "Non significatif",
      "lisa_I": 0.1417735769788872,
      "p_value": 0.3426,
      "significatif": false,
      "oppchovec": 6.304013654356737
    },
    "Sant'Andréa-di-Bozio": {
      "cluster": "Non significatif",
      "lisa_I": -0.015378681366157077,
      "p_value": 0.171,
      "significatif": false,
      "oppchovec": 4.980874000957573
    },
    "Balogna": {
      "cluster": "Non significatif",
      "lisa_I": 0.4654489847116889,
      "p_value": 0.1851,
      "significatif": false,
      "oppchovec": 3.222249037793292
    },
    "Campo": {
      "cluster": "Non significatif",
      "lisa_I": -0.23899185640909076,
      "p_value": 0.2226,
      "significatif": false,
      "oppchovec": 6.1111403414098655
    },
    "Foce": {
      "cluster": "Non significatif",
      "lisa_I": -0.36315793317481265,
      "p_value": 0.2854,
      "significatif": false,
      "oppchovec": 7.187351335474616
    },
    "Pietrosella": {
      "cluster": "Non significatif",
      "lisa_I": 1.0499660408790195,
      "p_value": 0.0579,
      "significatif": false,
      "oppchovec": 7.2903423705706505
    },
    "Propriano": {
      "cluster": "Non significatif",
      "lisa_I": -0.7576662081148712,
      "p_value": 0.0578,
      "significatif": false,
      "oppchovec": 3.426162174193234
    },
    "Zérubia": {
      "cluster": "Non significatif",
      "lisa_I": 0.5086718030370648,
      "p_value": 0.0418,
      "significatif": false,
      "oppchovec": 4.012707022617711
    },
    "Linguizzetta": {
      "cluster": "Non significatif",
      "lisa_I": 0.17325448844579652,
      "p_value": 0.4004,
      "significatif": false,
      "oppchovec": 2.5778106224050568
    },
    "Piedicorte-di-Gaggio": {
      "cluster": "Non significatif",
      "lisa_I": 1.0505622237291228,
      "p_value": 0.1049,
      "significatif": false,
      "oppchovec": 2.0870214966364355
    },
    "Brando": {
      "cluster": "Non significatif",
      "lisa_I": 1.6881237271806908,
      "p_value": 0.0383,
      "significatif": false,
      "oppchovec": 8.252638508226456
    },
    "Pancheraccia": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.4475597959927924,
      "p_value": 0.0054,
      "significatif": true,
      "oppchovec": 3.009188224432644
    },
    "Aiti": {
      "cluster": "Non significatif",
      "lisa_I": 0.3531135499553561,
      "p_value": 0.0187,
      "significatif": false,
      "oppchovec": 4.436893059600394
    },
    "Bustanico": {
      "cluster": "Non significatif",
      "lisa_I": -0.12647773666298723,
      "p_value": 0.3158,
      "significatif": false,
      "oppchovec": 4.119137260305506
    },
    "Cagnano": {
      "cluster": "Non significatif",
      "lisa_I": 0.13316436390832811,
      "p_value": 0.0995,
      "significatif": false,
      "oppchovec": 5.381948237470419
    },
    "Corscia": {
      "cluster": "Non significatif",
      "lisa_I": -0.12722923786204593,
      "p_value": 0.1488,
      "significatif": false,
      "oppchovec": 4.62139022088307
    },
    "Monte": {
      "cluster": "Non significatif",
      "lisa_I": 0.04812831420202626,
      "p_value": 0.4507,
      "significatif": false,
      "oppchovec": 3.607091595325864
    },
    "Porri": {
      "cluster": "Non significatif",
      "lisa_I": 0.9928657289481205,
      "p_value": 0.0612,
      "significatif": false,
      "oppchovec": 7.186456716012448
    },
    "Porta": {
      "cluster": "Non significatif",
      "lisa_I": 0.5420048852801815,
      "p_value": 0.1025,
      "significatif": false,
      "oppchovec": 3.543650236599131
    },
    "Speloncato": {
      "cluster": "Non significatif",
      "lisa_I": 0.014406987131022892,
      "p_value": 0.1736,
      "significatif": false,
      "oppchovec": 5.0876456178290175
    },
    "Cognocoli-Monticchi": {
      "cluster": "Non significatif",
      "lisa_I": -0.04832940128379612,
      "p_value": 0.4398,
      "significatif": false,
      "oppchovec": 3.950726548810149
    },
    "Villanova": {
      "cluster": "HH (High-High)",
      "lisa_I": 2.52354317553501,
      "p_value": 0.0003,
      "significatif": true,
      "oppchovec": 7.140612422768835
    },
    "Mausoléo": {
      "cluster": "Non significatif",
      "lisa_I": 0.0816964474927007,
      "p_value": 0.3765,
      "significatif": false,
      "oppchovec": 5.975781310932881
    },
    "Osani": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 0.8884218255015874,
      "p_value": 0.0086,
      "significatif": true,
      "oppchovec": 3.7236251329159438
    },
    "Aghione": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 3.1355097053537704,
      "p_value": 0.0016,
      "significatif": true,
      "oppchovec": 1.221871599520768
    },
    "Casabianca": {
      "cluster": "Non significatif",
      "lisa_I": 0.18367758070550028,
      "p_value": 0.2223,
      "significatif": false,
      "oppchovec": 4.208039991771481
    },
    "Focicchia": {
      "cluster": "Non significatif",
      "lisa_I": 0.1818095174526311,
      "p_value": 0.3157,
      "significatif": false,
      "oppchovec": 3.731763006034654
    },
    "Luri": {
      "cluster": "Non significatif",
      "lisa_I": -0.27314378153566454,
      "p_value": 0.1784,
      "significatif": false,
      "oppchovec": 6.044868005858128
    },
    "Nocario": {
      "cluster": "Non significatif",
      "lisa_I": 0.7108022853596703,
      "p_value": 0.0783,
      "significatif": false,
      "oppchovec": 3.2975498834615555
    },
    "San-Nicolao": {
      "cluster": "Non significatif",
      "lisa_I": -0.11604148702467039,
      "p_value": 0.3347,
      "significatif": false,
      "oppchovec": 4.100197749633502
    },
    "Serra-di-Ferro": {
      "cluster": "Non significatif",
      "lisa_I": 0.005286489241923111,
      "p_value": 0.4171,
      "significatif": false,
      "oppchovec": 5.126061634653062
    },
    "Sorbollano": {
      "cluster": "Non significatif",
      "lisa_I": 0.49109471116962605,
      "p_value": 0.0248,
      "significatif": false,
      "oppchovec": 4.163024322909462
    },
    "Felce": {
      "cluster": "Non significatif",
      "lisa_I": -0.26708894407109796,
      "p_value": 0.0967,
      "significatif": false,
      "oppchovec": 5.736556924136034
    },
    "Pioggiola": {
      "cluster": "Non significatif",
      "lisa_I": 0.0243458698300358,
      "p_value": 0.48,
      "significatif": false,
      "oppchovec": 7.582560594529362
    },
    "Valle-d'Alesani": {
      "cluster": "Non significatif",
      "lisa_I": -0.011968690039734562,
      "p_value": 0.4701,
      "significatif": false,
      "oppchovec": 4.449152379549062
    },
    "Palneca": {
      "cluster": "Non significatif",
      "lisa_I": 0.021365831196674397,
      "p_value": 0.4185,
      "significatif": false,
      "oppchovec": 5.411020513360704
    },
    "Peri": {
      "cluster": "Non significatif",
      "lisa_I": 1.155386420195867,
      "p_value": 0.0214,
      "significatif": false,
      "oppchovec": 6.904022956239688
    },
    "Rosazia": {
      "cluster": "Non significatif",
      "lisa_I": -0.035283539402527306,
      "p_value": 0.4642,
      "significatif": false,
      "oppchovec": 3.704386197015351
    },
    "Sollacaro": {
      "cluster": "Non significatif",
      "lisa_I": 0.04602208413217637,
      "p_value": 0.234,
      "significatif": false,
      "oppchovec": 4.821622058036535
    },
    "Aregno": {
      "cluster": "Non significatif",
      "lisa_I": 0.315834399963016,
      "p_value": 0.0771,
      "significatif": false,
      "oppchovec": 4.268532913390767
    },
    "Castellare-di-Casinca": {
      "cluster": "Non significatif",
      "lisa_I": 0.5001731713607919,
      "p_value": 0.1572,
      "significatif": false,
      "oppchovec": 6.715152799574643
    },
    "Castineta": {
      "cluster": "Non significatif",
      "lisa_I": 0.5513171597159359,
      "p_value": 0.1836,
      "significatif": false,
      "oppchovec": 2.960021400742548
    },
    "Pietra-di-Verde": {
      "cluster": "Non significatif",
      "lisa_I": 0.0431675853519992,
      "p_value": 0.2566,
      "significatif": false,
      "oppchovec": 5.261251123020877
    },
    "Calcatoggio": {
      "cluster": "HH (High-High)",
      "lisa_I": 1.3966558738371249,
      "p_value": 0.0008,
      "significatif": true,
      "oppchovec": 6.512903419968319
    },
    "Moca-Croce": {
      "cluster": "Non significatif",
      "lisa_I": -0.4631441479957378,
      "p_value": 0.2122,
      "significatif": false,
      "oppchovec": 6.97193145793162
    },
    "Albertacce": {
      "cluster": "Non significatif",
      "lisa_I": -0.05409028218096118,
      "p_value": 0.3945,
      "significatif": false,
      "oppchovec": 5.700988203358667
    },
    "Pie-d'Orezza": {
      "cluster": "Non significatif",
      "lisa_I": 0.3769229424816902,
      "p_value": 0.2744,
      "significatif": false,
      "oppchovec": 2.858330289831475
    },
    "Poggio-Mezzana": {
      "cluster": "Non significatif",
      "lisa_I": -0.03247922262481429,
      "p_value": 0.3771,
      "significatif": false,
      "oppchovec": 5.38505356965619
    },
    "Quercitello": {
      "cluster": "Non significatif",
      "lisa_I": -0.7816430587474564,
      "p_value": 0.0176,
      "significatif": false,
      "oppchovec": 6.323596585388608
    },
    "Vallecalle": {
      "cluster": "Non significatif",
      "lisa_I": 0.2820395662131554,
      "p_value": 0.1284,
      "significatif": false,
      "oppchovec": 5.867321684722584
    },
    "Olivese": {
      "cluster": "Non significatif",
      "lisa_I": 0.4202369494520575,
      "p_value": 0.0979,
      "significatif": false,
      "oppchovec": 3.921541010616249
    },
    "Sampolo": {
      "cluster": "Non significatif",
      "lisa_I": 0.0021523759280717655,
      "p_value": 0.4929,
      "significatif": false,
      "oppchovec": 5.7377441755097145
    },
    "Pietraserena": {
      "cluster": "Non significatif",
      "lisa_I": 1.0950790066073464,
      "p_value": 0.0508,
      "significatif": false,
      "oppchovec": 2.704191069309857
    },
    "Poggio-di-Nazza": {
      "cluster": "Non significatif",
      "lisa_I": 0.8204574500971613,
      "p_value": 0.1409,
      "significatif": false,
      "oppchovec": 2.422414748148019
    },
    "Sant'Antonino": {
      "cluster": "Non significatif",
      "lisa_I": 0.17986654538652258,
      "p_value": 0.1345,
      "significatif": false,
      "oppchovec": 4.486851560637883
    },
    "Santa-Reparata-di-Moriani": {
      "cluster": "Non significatif",
      "lisa_I": 0.008766278656896437,
      "p_value": 0.3342,
      "significatif": false,
      "oppchovec": 4.965161751208776
    },
    "Coti-Chiavari": {
      "cluster": "Non significatif",
      "lisa_I": -0.0795691972091579,
      "p_value": 0.4539,
      "significatif": false,
      "oppchovec": 7.182253127167951
    },
    "Figari": {
      "cluster": "Non significatif",
      "lisa_I": -0.0017280207659036448,
      "p_value": 0.2335,
      "significatif": false,
      "oppchovec": 5.027729892146311
    },
    "Altiani": {
      "cluster": "Non significatif",
      "lisa_I": -0.7920205384192888,
      "p_value": 0.0177,
      "significatif": false,
      "oppchovec": 6.342630744456027
    },
    "San-Gavino-di-Tenda": {
      "cluster": "Non significatif",
      "lisa_I": -0.011547725782244587,
      "p_value": 0.4642,
      "significatif": false,
      "oppchovec": 4.582255900787534
    },
    "Santo-Pietro-di-Tenda": {
      "cluster": "Non significatif",
      "lisa_I": -0.054110419228517455,
      "p_value": 0.4097,
      "significatif": false,
      "oppchovec": 4.187885166864063
    },
    "Santo-Pietro-di-Venaco": {
      "cluster": "Non significatif",
      "lisa_I": 0.0370501831694898,
      "p_value": 0.4439,
      "significatif": false,
      "oppchovec": 6.010322115840232
    },
    "Santa-Maria-Poggio": {
      "cluster": "Non significatif",
      "lisa_I": 0.02106891315230275,
      "p_value": 0.4323,
      "significatif": false,
      "oppchovec": 5.48273202907149
    },
    "Granace": {
      "cluster": "Non significatif",
      "lisa_I": 0.2242886614377412,
      "p_value": 0.3126,
      "significatif": false,
      "oppchovec": 6.637880407885866
    },
    "Parata": {
      "cluster": "Non significatif",
      "lisa_I": 0.7017136511400517,
      "p_value": 0.0653,
      "significatif": false,
      "oppchovec": 3.4242976899872235
    },
    "Silvareccio": {
      "cluster": "Non significatif",
      "lisa_I": 0.5753560421907756,
      "p_value": 0.0642,
      "significatif": false,
      "oppchovec": 6.292573191535991
    },
    "Bastelicaccia": {
      "cluster": "HH (High-High)",
      "lisa_I": 6.534170885704015,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 9.472274750547017
    },
    "Porto-Vecchio": {
      "cluster": "Non significatif",
      "lisa_I": -0.07142253738484979,
      "p_value": 0.4383,
      "significatif": false,
      "oppchovec": 3.3741821620976227
    },
    "Favalello": {
      "cluster": "Non significatif",
      "lisa_I": 0.1565892759348946,
      "p_value": 0.3288,
      "significatif": false,
      "oppchovec": 6.309653616794976
    },
    "Prunelli-di-Fiumorbo": {
      "cluster": "Non significatif",
      "lisa_I": 0.060859172639624724,
      "p_value": 0.151,
      "significatif": false,
      "oppchovec": 4.8374684496851525
    },
    "Ambiegna": {
      "cluster": "Non significatif",
      "lisa_I": 0.057362797471085775,
      "p_value": 0.2393,
      "significatif": false,
      "oppchovec": 5.318990935420198
    },
    "Cauro": {
      "cluster": "HH (High-High)",
      "lisa_I": 5.629957655085867,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 9.131936383441966
    },
    "Letia": {
      "cluster": "Non significatif",
      "lisa_I": -0.08176597188594852,
      "p_value": 0.3259,
      "significatif": false,
      "oppchovec": 5.648214753725076
    },
    "Santa-Lucia-di-Moriani": {
      "cluster": "Non significatif",
      "lisa_I": -0.004722511460524384,
      "p_value": 0.4778,
      "significatif": false,
      "oppchovec": 4.686014566302388
    },
    "Eccica-Suarella": {
      "cluster": "HH (High-High)",
      "lisa_I": 5.550604620745238,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 9.107886677259843
    },
    "Soveria": {
      "cluster": "Non significatif",
      "lisa_I": 0.25350426818514527,
      "p_value": 0.2069,
      "significatif": false,
      "oppchovec": 6.104926849975207
    },
    "San-Damiano": {
      "cluster": "Non significatif",
      "lisa_I": 0.12986491798258312,
      "p_value": 0.3336,
      "significatif": false,
      "oppchovec": 6.1207233574930795
    },
    "Crocicchia": {
      "cluster": "Non significatif",
      "lisa_I": 0.11722712487210094,
      "p_value": 0.1065,
      "significatif": false,
      "oppchovec": 4.716614331278196
    },
    "Cargiaca": {
      "cluster": "Non significatif",
      "lisa_I": 0.9828453185736791,
      "p_value": 0.0298,
      "significatif": false,
      "oppchovec": 3.2246435789180623
    },
    "Grossa": {
      "cluster": "Non significatif",
      "lisa_I": -0.04469634282233688,
      "p_value": 0.4069,
      "significatif": false,
      "oppchovec": 4.327206588481557
    },
    "Guargualé": {
      "cluster": "Non significatif",
      "lisa_I": -0.04367154450949063,
      "p_value": 0.4518,
      "significatif": false,
      "oppchovec": 3.6637867067604746
    },
    "Olmiccia": {
      "cluster": "Non significatif",
      "lisa_I": 0.23385189728003417,
      "p_value": 0.1482,
      "significatif": false,
      "oppchovec": 4.278844457385689
    },
    "Salice": {
      "cluster": "Non significatif",
      "lisa_I": -0.10891914299039712,
      "p_value": 0.1555,
      "significatif": false,
      "oppchovec": 5.397734673220268
    },
    "Ersa": {
      "cluster": "Non significatif",
      "lisa_I": 0.16232797333471283,
      "p_value": 0.2937,
      "significatif": false,
      "oppchovec": 4.024050089708895
    },
    "Muracciole": {
      "cluster": "Non significatif",
      "lisa_I": 0.5575379434284125,
      "p_value": 0.0416,
      "significatif": false,
      "oppchovec": 3.9285480962971766
    },
    "Piano": {
      "cluster": "Non significatif",
      "lisa_I": -0.035170818355424606,
      "p_value": 0.4612,
      "significatif": false,
      "oppchovec": 6.177484541535984
    },
    "Pino": {
      "cluster": "Non significatif",
      "lisa_I": 0.2134943834177288,
      "p_value": 0.2599,
      "significatif": false,
      "oppchovec": 3.9043785393160735
    },
    "Santa-Reparata-di-Balagna": {
      "cluster": "Non significatif",
      "lisa_I": 0.1339305871650094,
      "p_value": 0.3974,
      "significatif": false,
      "oppchovec": 7.021462415483524
    },
    "Aullène": {
      "cluster": "Non significatif",
      "lisa_I": 1.5316648330773082,
      "p_value": 0.0209,
      "significatif": false,
      "oppchovec": 2.4075421541269755
    },
    "Azilone-Ampaza": {
      "cluster": "Non significatif",
      "lisa_I": 0.013286924356073796,
      "p_value": 0.4516,
      "significatif": false,
      "oppchovec": 4.66702507669466
    },
    "Santa-Maria-di-Lota": {
      "cluster": "HH (High-High)",
      "lisa_I": 2.4797931099939947,
      "p_value": 0.003,
      "significatif": true,
      "oppchovec": 7.946778292734587
    },
    "Petreto-Bicchisano": {
      "cluster": "Non significatif",
      "lisa_I": -0.16998358634250837,
      "p_value": 0.2534,
      "significatif": false,
      "oppchovec": 5.899507743614175
    },
    "Vero": {
      "cluster": "Non significatif",
      "lisa_I": 0.04723672843192425,
      "p_value": 0.1911,
      "significatif": false,
      "oppchovec": 5.222229303134017
    },
    "Bastia": {
      "cluster": "LH (Low-High)",
      "lisa_I": -2.4828419045586445,
      "p_value": 0.0007,
      "significatif": true,
      "oppchovec": 2.676803345501958
    },
    "Érone": {
      "cluster": "Non significatif",
      "lisa_I": 1.4074650448300863,
      "p_value": 0.1621,
      "significatif": false,
      "oppchovec": 0.0
    },
    "Ville-di-Paraso": {
      "cluster": "Non significatif",
      "lisa_I": 0.17441052171442534,
      "p_value": 0.0956,
      "significatif": false,
      "oppchovec": 5.484583383990214
    },
    "Sartène": {
      "cluster": "Non significatif",
      "lisa_I": 0.025595363059988534,
      "p_value": 0.451,
      "significatif": false,
      "oppchovec": 4.350453299178418
    },
    "Sant'Andréa-d'Orcino": {
      "cluster": "Non significatif",
      "lisa_I": 0.25308889489270575,
      "p_value": 0.0699,
      "significatif": false,
      "oppchovec": 5.6066478521654854
    },
    "Algajola": {
      "cluster": "Non significatif",
      "lisa_I": -0.017040445394322267,
      "p_value": 0.4593,
      "significatif": false,
      "oppchovec": 5.549145068318882
    },
    "Azzana": {
      "cluster": "Non significatif",
      "lisa_I": 0.23890728460903926,
      "p_value": 0.1714,
      "significatif": false,
      "oppchovec": 4.1751792044411475
    },
    "Cargèse": {
      "cluster": "Non significatif",
      "lisa_I": -0.05589848300305098,
      "p_value": 0.2451,
      "significatif": false,
      "oppchovec": 5.308067771520161
    },
    "Serra-di-Scopamène": {
      "cluster": "Non significatif",
      "lisa_I": 1.5502482575625567,
      "p_value": 0.0152,
      "significatif": false,
      "oppchovec": 2.498649444306717
    },
    "Borgo": {
      "cluster": "Non significatif",
      "lisa_I": 0.9854939556066415,
      "p_value": 0.0283,
      "significatif": false,
      "oppchovec": 6.741558744647449
    },
    "Pero-Casevecchie": {
      "cluster": "Non significatif",
      "lisa_I": -0.026262617344446376,
      "p_value": 0.1138,
      "significatif": false,
      "oppchovec": 4.96218888626776
    },
    "Venzolasca": {
      "cluster": "Non significatif",
      "lisa_I": 0.08470351584958506,
      "p_value": 0.1192,
      "significatif": false,
      "oppchovec": 5.279409790643869
    },
    "Vico": {
      "cluster": "Non significatif",
      "lisa_I": -0.10877560000235732,
      "p_value": 0.3506,
      "significatif": false,
      "oppchovec": 5.977266596454228
    },
    "Casamaccioli": {
      "cluster": "Non significatif",
      "lisa_I": -0.03297168979656798,
      "p_value": 0.328,
      "significatif": false,
      "oppchovec": 4.770687505005874
    },
    "Corte": {
      "cluster": "Non significatif",
      "lisa_I": -0.006121260406968668,
      "p_value": 0.1827,
      "significatif": false,
      "oppchovec": 5.012712289037103
    },
    "Lumio": {
      "cluster": "Non significatif",
      "lisa_I": -0.23110491519240983,
      "p_value": 0.2006,
      "significatif": false,
      "oppchovec": 5.964283211862076
    },
    "Urtaca": {
      "cluster": "Non significatif",
      "lisa_I": -0.15293441185481355,
      "p_value": 0.3401,
      "significatif": false,
      "oppchovec": 6.2774250300602565
    },
    "Giuncheto": {
      "cluster": "Non significatif",
      "lisa_I": 0.13735205357271293,
      "p_value": 0.1265,
      "significatif": false,
      "oppchovec": 5.44294514614778
    },
    "Olmo": {
      "cluster": "Non significatif",
      "lisa_I": -0.26710963996271636,
      "p_value": 0.3729,
      "significatif": false,
      "oppchovec": 2.1146611499073553
    },
    "Palasca": {
      "cluster": "Non significatif",
      "lisa_I": -0.31557226797887333,
      "p_value": 0.0449,
      "significatif": false,
      "oppchovec": 4.424749089929506
    },
    "Piedigriggio": {
      "cluster": "Non significatif",
      "lisa_I": 0.6287986023091205,
      "p_value": 0.1114,
      "significatif": false,
      "oppchovec": 6.785948079507502
    },
    "Coggia": {
      "cluster": "Non significatif",
      "lisa_I": 0.1827416210190631,
      "p_value": 0.2812,
      "significatif": false,
      "oppchovec": 6.182505886764369
    },
    "Forciolo": {
      "cluster": "Non significatif",
      "lisa_I": -0.47369441888465236,
      "p_value": 0.1401,
      "significatif": false,
      "oppchovec": 6.525931499176188
    },
    "Loreto-di-Tallano": {
      "cluster": "Non significatif",
      "lisa_I": 0.9892986037859155,
      "p_value": 0.0561,
      "significatif": false,
      "oppchovec": 2.8562840988723703
    },
    "Cambia": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.3188773811972037,
      "p_value": 0.0005,
      "significatif": true,
      "oppchovec": 3.613303735704965
    },
    "Arbellara": {
      "cluster": "Non significatif",
      "lisa_I": 0.015078888497066527,
      "p_value": 0.4857,
      "significatif": false,
      "oppchovec": 3.6261163890405057
    },
    "Bocognano": {
      "cluster": "Non significatif",
      "lisa_I": 0.17258056589721268,
      "p_value": 0.0971,
      "significatif": false,
      "oppchovec": 4.576146792823478
    },
    "Renno": {
      "cluster": "Non significatif",
      "lisa_I": -0.008692222086344802,
      "p_value": 0.2432,
      "significatif": false,
      "oppchovec": 5.078148326485696
    },
    "Campile": {
      "cluster": "Non significatif",
      "lisa_I": 0.03726171814240885,
      "p_value": 0.3462,
      "significatif": false,
      "oppchovec": 4.713444991810475
    },
    "Gavignano": {
      "cluster": "Non significatif",
      "lisa_I": 0.45190506193358193,
      "p_value": 0.1998,
      "significatif": false,
      "oppchovec": 3.183132881326744
    },
    "Casaglione": {
      "cluster": "Non significatif",
      "lisa_I": 0.13533871035672698,
      "p_value": 0.195,
      "significatif": false,
      "oppchovec": 5.583674689454038
    },
    "Bigorno": {
      "cluster": "Non significatif",
      "lisa_I": -0.284657976225168,
      "p_value": 0.2355,
      "significatif": false,
      "oppchovec": 3.672461785914553
    },
    "Carcheto-Brustico": {
      "cluster": "Non significatif",
      "lisa_I": 0.09603311414646697,
      "p_value": 0.033,
      "significatif": false,
      "oppchovec": 4.853795457986399
    },
    "Castirla": {
      "cluster": "Non significatif",
      "lisa_I": 0.08159959621265331,
      "p_value": 0.2935,
      "significatif": false,
      "oppchovec": 5.570464487624519
    },
    "Scolca": {
      "cluster": "Non significatif",
      "lisa_I": 0.2341755620454043,
      "p_value": 0.2553,
      "significatif": false,
      "oppchovec": 6.293495400485018
    },
    "Tallone": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 0.4872622771984671,
      "p_value": 0.0013,
      "significatif": true,
      "oppchovec": 4.4645734131776305
    },
    "Bilia": {
      "cluster": "Non significatif",
      "lisa_I": -0.05433615732746715,
      "p_value": 0.4563,
      "significatif": false,
      "oppchovec": 6.52412886074663
    },
    "Marignana": {
      "cluster": "Non significatif",
      "lisa_I": 0.6875991665298286,
      "p_value": 0.0694,
      "significatif": false,
      "oppchovec": 3.3964860652226685
    },
    "Piana": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 0.7446390534552124,
      "p_value": 0.0034,
      "significatif": true,
      "oppchovec": 4.058856972636823
    },
    "Rospigliani": {
      "cluster": "Non significatif",
      "lisa_I": 0.552512629022682,
      "p_value": 0.2048,
      "significatif": false,
      "oppchovec": 2.7089300985444495
    },
    "Talasani": {
      "cluster": "Non significatif",
      "lisa_I": 0.01121312906630367,
      "p_value": 0.4545,
      "significatif": false,
      "oppchovec": 5.419314522080445
    },
    "Valle-di-Campoloro": {
      "cluster": "Non significatif",
      "lisa_I": 0.04166970237935006,
      "p_value": 0.4399,
      "significatif": false,
      "oppchovec": 6.094009874780017
    },
    "Rezza": {
      "cluster": "Non significatif",
      "lisa_I": 0.6334584101812165,
      "p_value": 0.0818,
      "significatif": false,
      "oppchovec": 3.4400931052871684
    },
    "Poggio-Marinaccio": {
      "cluster": "Non significatif",
      "lisa_I": 0.13996608040426814,
      "p_value": 0.1209,
      "significatif": false,
      "oppchovec": 4.6231966323579705
    },
    "Lecci": {
      "cluster": "Non significatif",
      "lisa_I": -0.20457270585793239,
      "p_value": 0.2517,
      "significatif": false,
      "oppchovec": 6.068399142726342
    },
    "Viggianello": {
      "cluster": "Non significatif",
      "lisa_I": -0.23120306075231495,
      "p_value": 0.3662,
      "significatif": false,
      "oppchovec": 7.216038057887583
    },
    "San-Gavino-d'Ampugnani": {
      "cluster": "Non significatif",
      "lisa_I": 0.38681050983087556,
      "p_value": 0.0704,
      "significatif": false,
      "oppchovec": 5.901860838013614
    },
    "San-Lorenzo": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 0.860030233497154,
      "p_value": 0.002,
      "significatif": true,
      "oppchovec": 3.966590624197059
    },
    "Valle-d'Orezza": {
      "cluster": "Non significatif",
      "lisa_I": 0.8242448324005343,
      "p_value": 0.0273,
      "significatif": false,
      "oppchovec": 3.557466670710352
    },
    "Zoza": {
      "cluster": "Non significatif",
      "lisa_I": 0.7233832664097247,
      "p_value": 0.0307,
      "significatif": false,
      "oppchovec": 3.69045367806844
    },
    "Lano": {
      "cluster": "Non significatif",
      "lisa_I": 0.1786259625956347,
      "p_value": 0.037,
      "significatif": false,
      "oppchovec": 4.686187907128599
    },
    "Mazzola": {
      "cluster": "Non significatif",
      "lisa_I": 0.009356202668262413,
      "p_value": 0.4718,
      "significatif": false,
      "oppchovec": 4.653895007570746
    },
    "Scata": {
      "cluster": "Non significatif",
      "lisa_I": 0.02396781063506886,
      "p_value": 0.2519,
      "significatif": false,
      "oppchovec": 5.160808987008632
    },
    "Grosseto-Prugna": {
      "cluster": "HH (High-High)",
      "lisa_I": 3.9933947292630356,
      "p_value": 0.0003,
      "significatif": true,
      "oppchovec": 8.384002953934067
    },
    "Ucciani": {
      "cluster": "Non significatif",
      "lisa_I": 0.30152402401262235,
      "p_value": 0.1239,
      "significatif": false,
      "oppchovec": 5.924561867572059
    },
    "Campi": {
      "cluster": "Non significatif",
      "lisa_I": 0.5010611106290835,
      "p_value": 0.2328,
      "significatif": false,
      "oppchovec": 7.463514233537021
    },
    "Monacia-d'Orezza": {
      "cluster": "Non significatif",
      "lisa_I": 0.6320585136824993,
      "p_value": 0.1558,
      "significatif": false,
      "oppchovec": 2.8642596507776785
    },
    "Pianello": {
      "cluster": "Non significatif",
      "lisa_I": -0.0035632426819754964,
      "p_value": 0.4652,
      "significatif": false,
      "oppchovec": 4.861207030252447
    },
    "Argiusta-Moriccio": {
      "cluster": "Non significatif",
      "lisa_I": -0.0023991834955072442,
      "p_value": 0.4926,
      "significatif": false,
      "oppchovec": 3.936961922499572
    },
    "Bonifacio": {
      "cluster": "Non significatif",
      "lisa_I": 0.041693371211596164,
      "p_value": 0.4302,
      "significatif": false,
      "oppchovec": 4.25213065780002
    },
    "San-Gavino-di-Carbini": {
      "cluster": "Non significatif",
      "lisa_I": 0.04152737139080158,
      "p_value": 0.3433,
      "significatif": false,
      "oppchovec": 4.685371012653668
    },
    "Tolla": {
      "cluster": "Non significatif",
      "lisa_I": 0.1622526783808316,
      "p_value": 0.2598,
      "significatif": false,
      "oppchovec": 5.923619830376047
    },
    "Centuri": {
      "cluster": "Non significatif",
      "lisa_I": 0.13174174357230858,
      "p_value": 0.1254,
      "significatif": false,
      "oppchovec": 4.640060173442629
    },
    "Piazzole": {
      "cluster": "Non significatif",
      "lisa_I": -0.6898834171411226,
      "p_value": 0.0589,
      "significatif": false,
      "oppchovec": 6.5609663359342285
    },
    "Tasso": {
      "cluster": "Non significatif",
      "lisa_I": -0.21450876424026158,
      "p_value": 0.2528,
      "significatif": false,
      "oppchovec": 3.918542097604098
    },
    "Moïta": {
      "cluster": "Non significatif",
      "lisa_I": -0.2018089809860481,
      "p_value": 0.069,
      "significatif": false,
      "oppchovec": 4.584657681286346
    },
    "Stazzona": {
      "cluster": "Non significatif",
      "lisa_I": 0.1821743401085913,
      "p_value": 0.0301,
      "significatif": false,
      "oppchovec": 4.698068176874116
    },
    "Cannelle": {
      "cluster": "Non significatif",
      "lisa_I": 0.34726416064411075,
      "p_value": 0.0519,
      "significatif": false,
      "oppchovec": 5.737221956019757
    },
    "Olmeto": {
      "cluster": "Non significatif",
      "lisa_I": -0.21342766723834952,
      "p_value": 0.2857,
      "significatif": false,
      "oppchovec": 6.325181047807038
    },
    "Cervione": {
      "cluster": "Non significatif",
      "lisa_I": 0.07355873025667141,
      "p_value": 0.3741,
      "significatif": false,
      "oppchovec": 5.871487343509956
    },
    "Giuncaggio": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 2.3035439820956634,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 2.8408110182128574
    },
    "Nessa": {
      "cluster": "Non significatif",
      "lisa_I": 0.08180797886683544,
      "p_value": 0.2818,
      "significatif": false,
      "oppchovec": 5.536700220092262
    },
    "Novella": {
      "cluster": "Non significatif",
      "lisa_I": 0.03704722725646733,
      "p_value": 0.4276,
      "significatif": false,
      "oppchovec": 5.8038742095213856
    },
    "Levie": {
      "cluster": "Non significatif",
      "lisa_I": 0.18241381264980103,
      "p_value": 0.2131,
      "significatif": false,
      "oppchovec": 4.243758146868422
    },
    "Castiglione": {
      "cluster": "Non significatif",
      "lisa_I": 0.15903763201438942,
      "p_value": 0.104,
      "significatif": false,
      "oppchovec": 5.459709299400384
    },
    "Rogliano": {
      "cluster": "Non significatif",
      "lisa_I": -0.03669025744490915,
      "p_value": 0.182,
      "significatif": false,
      "oppchovec": 5.176167565292818
    },
    "Vignale": {
      "cluster": "Non significatif",
      "lisa_I": 0.17783232539807903,
      "p_value": 0.2811,
      "significatif": false,
      "oppchovec": 6.126228873631275
    },
    "Partinello": {
      "cluster": "Non significatif",
      "lisa_I": 1.4445573934311964,
      "p_value": 0.0236,
      "significatif": false,
      "oppchovec": 2.5006907903844167
    },
    "Ghisonaccia": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.7945844769172279,
      "p_value": 0.0017,
      "significatif": true,
      "oppchovec": 2.783798136021317
    },
    "Tox": {
      "cluster": "Non significatif",
      "lisa_I": 0.048179713300729475,
      "p_value": 0.2382,
      "significatif": false,
      "oppchovec": 5.270679328338027
    },
    "Volpajola": {
      "cluster": "Non significatif",
      "lisa_I": 0.22650349763991157,
      "p_value": 0.2896,
      "significatif": false,
      "oppchovec": 6.495160787882347
    },
    "Zicavo": {
      "cluster": "Non significatif",
      "lisa_I": 0.39798266168735996,
      "p_value": 0.1144,
      "significatif": false,
      "oppchovec": 3.8807447862886435
    },
    "Alando": {
      "cluster": "Non significatif",
      "lisa_I": 0.07532743393930556,
      "p_value": 0.2992,
      "significatif": false,
      "oppchovec": 5.5412341179570745
    },
    "Croce": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 0.9907975536370439,
      "p_value": 0.0014,
      "significatif": true,
      "oppchovec": 3.8322197779043448
    },
    "Feliceto": {
      "cluster": "Non significatif",
      "lisa_I": -0.04533004291651594,
      "p_value": 0.435,
      "significatif": false,
      "oppchovec": 4.011196222706316
    },
    "Vezzani": {
      "cluster": "Non significatif",
      "lisa_I": 1.3857524096210303,
      "p_value": 0.021,
      "significatif": false,
      "oppchovec": 2.663167032168998
    },
    "Afa": {
      "cluster": "HH (High-High)",
      "lisa_I": 7.094575719052454,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 10.0
    },
    "Cardo-Torgia": {
      "cluster": "Non significatif",
      "lisa_I": -0.33390171834668175,
      "p_value": 0.2013,
      "significatif": false,
      "oppchovec": 3.6509576868545803
    },
    "Tavaco": {
      "cluster": "Non significatif",
      "lisa_I": 0.9903321432569825,
      "p_value": 0.0358,
      "significatif": false,
      "oppchovec": 6.826584989137743
    },
    "Biguglia": {
      "cluster": "Non significatif",
      "lisa_I": 1.2567740183179787,
      "p_value": 0.0888,
      "significatif": false,
      "oppchovec": 8.191602044338884
    },
    "Carticasi": {
      "cluster": "Non significatif",
      "lisa_I": 0.38031165342625345,
      "p_value": 0.1804,
      "significatif": false,
      "oppchovec": 3.570391876022199
    },
    "Cateri": {
      "cluster": "Non significatif",
      "lisa_I": 0.5652081173182579,
      "p_value": 0.0326,
      "significatif": false,
      "oppchovec": 3.9703515935645455
    },
    "Giocatojo": {
      "cluster": "Non significatif",
      "lisa_I": 0.3961731714977849,
      "p_value": 0.232,
      "significatif": false,
      "oppchovec": 3.1476816721962715
    },
    "Morosaglia": {
      "cluster": "Non significatif",
      "lisa_I": -0.011069496589202357,
      "p_value": 0.0826,
      "significatif": false,
      "oppchovec": 5.0636094588325555
    },
    "Quasquara": {
      "cluster": "Non significatif",
      "lisa_I": -0.10531852909888176,
      "p_value": 0.4211,
      "significatif": false,
      "oppchovec": 2.9894010314169464
    },
    "Barbaggio": {
      "cluster": "Non significatif",
      "lisa_I": 0.6264965268398934,
      "p_value": 0.0459,
      "significatif": false,
      "oppchovec": 6.2572840814391215
    },
    "Popolasca": {
      "cluster": "Non significatif",
      "lisa_I": 0.555682771574152,
      "p_value": 0.0342,
      "significatif": false,
      "oppchovec": 6.028417398056831
    },
    "Orto": {
      "cluster": "Non significatif",
      "lisa_I": 0.23477312553753857,
      "p_value": 0.1208,
      "significatif": false,
      "oppchovec": 4.338478834746558
    },
    "Pianottoli-Caldarello": {
      "cluster": "Non significatif",
      "lisa_I": 0.012246861325217372,
      "p_value": 0.4297,
      "significatif": false,
      "oppchovec": 5.3187170927319505
    },
    "Urbalacone": {
      "cluster": "Non significatif",
      "lisa_I": -0.10590603558587519,
      "p_value": 0.2377,
      "significatif": false,
      "oppchovec": 5.540425934163738
    },
    "Canari": {
      "cluster": "Non significatif",
      "lisa_I": 0.01060948749870526,
      "p_value": 0.4458,
      "significatif": false,
      "oppchovec": 4.791638465119254
    },
    "Tralonca": {
      "cluster": "Non significatif",
      "lisa_I": 0.0908410833706644,
      "p_value": 0.2588,
      "significatif": false,
      "oppchovec": 5.5435662481742165
    },
    "Vescovato": {
      "cluster": "Non significatif",
      "lisa_I": 0.013875214028723657,
      "p_value": 0.4401,
      "significatif": false,
      "oppchovec": 5.428496062922661
    },
    "Lopigna": {
      "cluster": "Non significatif",
      "lisa_I": 0.0008388827190067477,
      "p_value": 0.4825,
      "significatif": false,
      "oppchovec": 5.20480804192405
    },
    "Matra": {
      "cluster": "Non significatif",
      "lisa_I": 0.12722705380638552,
      "p_value": 0.4135,
      "significatif": false,
      "oppchovec": 7.449357144046348
    },
    "Penta-Acquatella": {
      "cluster": "Non significatif",
      "lisa_I": 0.10547898321893834,
      "p_value": 0.1941,
      "significatif": false,
      "oppchovec": 4.612498593109697
    },
    "Pietralba": {
      "cluster": "Non significatif",
      "lisa_I": -0.12654879032848496,
      "p_value": 0.372,
      "significatif": false,
      "oppchovec": 6.302764140769767
    },
    "Prunelli-di-Casacconi": {
      "cluster": "Non significatif",
      "lisa_I": -0.0820310023876369,
      "p_value": 0.387,
      "significatif": false,
      "oppchovec": 5.9559782628495315
    },
    "Ventiseri": {
      "cluster": "Non significatif",
      "lisa_I": -0.08541753397266845,
      "p_value": 0.4491,
      "significatif": false,
      "oppchovec": 6.976597124412387
    },
    "Arro": {
      "cluster": "Non significatif",
      "lisa_I": -0.1557409779356881,
      "p_value": 0.2044,
      "significatif": false,
      "oppchovec": 4.375619450604354
    },
    "Carbuccia": {
      "cluster": "Non significatif",
      "lisa_I": 0.4324487207915936,
      "p_value": 0.0236,
      "significatif": false,
      "oppchovec": 5.745428047617272
    },
    "Sari-Solenzara": {
      "cluster": "Non significatif",
      "lisa_I": -0.030553632012875677,
      "p_value": 0.4077,
      "significatif": false,
      "oppchovec": 5.45921063245376
    },
    "Ajaccio": {
      "cluster": "LH (Low-High)",
      "lisa_I": -1.607681143627725,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 3.9487089712618664
    },
    "Mela": {
      "cluster": "Non significatif",
      "lisa_I": 0.39328841091774763,
      "p_value": 0.1656,
      "significatif": false,
      "oppchovec": 3.617705426127152
    },
    "Calenzana": {
      "cluster": "Non significatif",
      "lisa_I": -0.03902839694050512,
      "p_value": 0.3585,
      "significatif": false,
      "oppchovec": 5.3924511265980835
    },
    "Manso": {
      "cluster": "Non significatif",
      "lisa_I": -0.21984659942809384,
      "p_value": 0.2626,
      "significatif": false,
      "oppchovec": 6.208035228091684
    },
    "Montegrosso": {
      "cluster": "Non significatif",
      "lisa_I": -0.3038957052322451,
      "p_value": 0.0451,
      "significatif": false,
      "oppchovec": 5.655274454734565
    },
    "Nonza": {
      "cluster": "Non significatif",
      "lisa_I": -0.5382893362013075,
      "p_value": 0.2473,
      "significatif": false,
      "oppchovec": 7.703057485642293
    },
    "Vallica": {
      "cluster": "Non significatif",
      "lisa_I": -0.2004849447585751,
      "p_value": 0.0604,
      "significatif": false,
      "oppchovec": 4.607274377207864
    },
    "Velone-Orneto": {
      "cluster": "Non significatif",
      "lisa_I": 0.42867093622886976,
      "p_value": 0.1692,
      "significatif": false,
      "oppchovec": 6.5999818328688376
    },
    "San-Gavino-di-Fiumorbo": {
      "cluster": "Non significatif",
      "lisa_I": 0.034641854853331454,
      "p_value": 0.473,
      "significatif": false,
      "oppchovec": 3.539482634992499
    },
    "Conca": {
      "cluster": "Non significatif",
      "lisa_I": -0.0008261374192529862,
      "p_value": 0.488,
      "significatif": false,
      "oppchovec": 4.7186187344849
    },
    "Verdèse": {
      "cluster": "Non significatif",
      "lisa_I": 0.7162545360113612,
      "p_value": 0.1382,
      "significatif": false,
      "oppchovec": 2.7183155128924548
    },
    "Monacia-d'Aullène": {
      "cluster": "Non significatif",
      "lisa_I": -0.0005656508349889575,
      "p_value": 0.2532,
      "significatif": false,
      "oppchovec": 5.0328340331181165
    },
    "Pruno": {
      "cluster": "Non significatif",
      "lisa_I": 0.5924434235742372,
      "p_value": 0.0688,
      "significatif": false,
      "oppchovec": 6.374193205464022
    },
    "Solaro": {
      "cluster": "Non significatif",
      "lisa_I": 0.09137442918926772,
      "p_value": 0.3503,
      "significatif": false,
      "oppchovec": 5.927012255353081
    },
    "Taglio-Isolaccio": {
      "cluster": "Non significatif",
      "lisa_I": -0.02112276520512997,
      "p_value": 0.1929,
      "significatif": false,
      "oppchovec": 4.950748590831277
    },
    "Zuani": {
      "cluster": "Non significatif",
      "lisa_I": -0.015870807243448557,
      "p_value": 0.4543,
      "significatif": false,
      "oppchovec": 4.431172002079748
    },
    "Casanova": {
      "cluster": "Non significatif",
      "lisa_I": 0.12925366758485726,
      "p_value": 0.3482,
      "significatif": false,
      "oppchovec": 6.281405115678798
    },
    "Poggio-d'Oletta": {
      "cluster": "Non significatif",
      "lisa_I": 2.4328939809052095,
      "p_value": 0.0146,
      "significatif": false,
      "oppchovec": 8.651957537930201
    },
    "Zonza": {
      "cluster": "Non significatif",
      "lisa_I": -0.025408521811276296,
      "p_value": 0.3695,
      "significatif": false,
      "oppchovec": 5.288573810368348
    },
    "Erbajolo": {
      "cluster": "Non significatif",
      "lisa_I": 0.10799520043623043,
      "p_value": 0.2886,
      "significatif": false,
      "oppchovec": 5.747460444193996
    },
    "Rapaggio": {
      "cluster": "Non significatif",
      "lisa_I": 0.35746063708352066,
      "p_value": 0.1879,
      "significatif": false,
      "oppchovec": 3.6188896029342543
    },
    "Rapale": {
      "cluster": "Non significatif",
      "lisa_I": 0.01009166675012691,
      "p_value": 0.2402,
      "significatif": false,
      "oppchovec": 5.086427039700498
    },
    "Serra-di-Fiumorbo": {
      "cluster": "Non significatif",
      "lisa_I": -0.02045754575697783,
      "p_value": 0.46,
      "significatif": false,
      "oppchovec": 5.658676465312461
    },
    "Arbori": {
      "cluster": "Non significatif",
      "lisa_I": -0.04384450323547037,
      "p_value": 0.4205,
      "significatif": false,
      "oppchovec": 5.741200856700731
    },
    "Piedicroce": {
      "cluster": "HL (High-Low)",
      "lisa_I": -1.1306461671652268,
      "p_value": 0.0075,
      "significatif": true,
      "oppchovec": 6.705097065893143
    },
    "Pila-Canale": {
      "cluster": "Non significatif",
      "lisa_I": 0.4432659780386068,
      "p_value": 0.1462,
      "significatif": false,
      "oppchovec": 3.567647146714743
    },
    "Noceta": {
      "cluster": "Non significatif",
      "lisa_I": 0.058928807564810635,
      "p_value": 0.4255,
      "significatif": false,
      "oppchovec": 3.991751839233677
    },
    "Cozzano": {
      "cluster": "Non significatif",
      "lisa_I": -0.045576359972095325,
      "p_value": 0.3911,
      "significatif": false,
      "oppchovec": 4.39441926307759
    },
    "Cuttoli-Corticchiato": {
      "cluster": "HH (High-High)",
      "lisa_I": 2.7252967093907867,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 7.252306983633953
    },
    "Barrettali": {
      "cluster": "Non significatif",
      "lisa_I": 0.033608758527939014,
      "p_value": 0.4334,
      "significatif": false,
      "oppchovec": 4.386102460307221
    },
    "Monticello": {
      "cluster": "Non significatif",
      "lisa_I": 0.6579414830874315,
      "p_value": 0.0365,
      "significatif": false,
      "oppchovec": 6.226954739666782
    },
    "Ota": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 2.6417439572982313,
      "p_value": 0.0008,
      "significatif": true,
      "oppchovec": 2.0590768857755664
    },
    "Pastricciola": {
      "cluster": "Non significatif",
      "lisa_I": 0.8592542631646816,
      "p_value": 0.0668,
      "significatif": false,
      "oppchovec": 3.0041556191925656
    },
    "Sari-d'Orcino": {
      "cluster": "Non significatif",
      "lisa_I": 0.18365179274937227,
      "p_value": 0.2518,
      "significatif": false,
      "oppchovec": 6.0208459041801
    },
    "Aléria": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.2535652788686849,
      "p_value": 0.0004,
      "significatif": true,
      "oppchovec": 3.7705108506548637
    },
    "Antisanti": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 2.874409827968863,
      "p_value": 0.0009,
      "significatif": true,
      "oppchovec": 1.752855395783452
    },
    "Isolaccio-di-Fiumorbo": {
      "cluster": "Non significatif",
      "lisa_I": 0.11311274460519337,
      "p_value": 0.0931,
      "significatif": false,
      "oppchovec": 4.736447390763395
    },
    "Canale-di-Verde": {
      "cluster": "Non significatif",
      "lisa_I": -0.04839363595129469,
      "p_value": 0.2137,
      "significatif": false,
      "oppchovec": 5.242411156981267
    },
    "Furiani": {
      "cluster": "Non significatif",
      "lisa_I": 1.7730002884863791,
      "p_value": 0.028,
      "significatif": false,
      "oppchovec": 8.080992266689863
    },
    "Oletta": {
      "cluster": "Non significatif",
      "lisa_I": 1.0841806454296876,
      "p_value": 0.0269,
      "significatif": false,
      "oppchovec": 6.874305595162763
    },
    "Sorio": {
      "cluster": "Non significatif",
      "lisa_I": -0.15209044620292542,
      "p_value": 0.2936,
      "significatif": false,
      "oppchovec": 4.010682778553818
    },
    "Carpineto": {
      "cluster": "Non significatif",
      "lisa_I": 0.2309665033821838,
      "p_value": 0.0725,
      "significatif": false,
      "oppchovec": 4.477129166197401
    },
    "Castellare-di-Mercurio": {
      "cluster": "Non significatif",
      "lisa_I": 0.03027084155792416,
      "p_value": 0.1088,
      "significatif": false,
      "oppchovec": 5.118802925406842
    },
    "Lucciana": {
      "cluster": "Non significatif",
      "lisa_I": 0.3077352070779009,
      "p_value": 0.0994,
      "significatif": false,
      "oppchovec": 5.842200102240483
    },
    "Poggio-di-Venaco": {
      "cluster": "Non significatif",
      "lisa_I": -0.4694981863137898,
      "p_value": 0.0858,
      "significatif": false,
      "oppchovec": 3.9001226086649456
    },
    "Corbara": {
      "cluster": "Non significatif",
      "lisa_I": -0.6042940242478507,
      "p_value": 0.2544,
      "significatif": false,
      "oppchovec": 8.089344106937663
    },
    "Muro": {
      "cluster": "Non significatif",
      "lisa_I": 0.06879125948442115,
      "p_value": 0.0655,
      "significatif": false,
      "oppchovec": 4.876005911810395
    },
    "Olmeta-di-Tuda": {
      "cluster": "Non significatif",
      "lisa_I": 0.6598846642749078,
      "p_value": 0.0165,
      "significatif": false,
      "oppchovec": 6.041874337918487
    },
    "Belvédère-Campomoro": {
      "cluster": "Non significatif",
      "lisa_I": -0.10874231531568239,
      "p_value": 0.3779,
      "significatif": false,
      "oppchovec": 6.1548510951146795
    },
    "Murzo": {
      "cluster": "Non significatif",
      "lisa_I": 0.009778719066742696,
      "p_value": 0.4156,
      "significatif": false,
      "oppchovec": 4.888771697656772
    },
    "Murato": {
      "cluster": "Non significatif",
      "lisa_I": 0.01235327811377887,
      "p_value": 0.4092,
      "significatif": false,
      "oppchovec": 4.865198467041699
    },
    "Saint-Florent": {
      "cluster": "Non significatif",
      "lisa_I": 0.08371427002687853,
      "p_value": 0.0331,
      "significatif": false,
      "oppchovec": 5.185248848615154
    },
    "San-Giuliano": {
      "cluster": "Non significatif",
      "lisa_I": -0.6179187823906768,
      "p_value": 0.1449,
      "significatif": false,
      "oppchovec": 3.06297559198556
    },
    "Olcani": {
      "cluster": "Non significatif",
      "lisa_I": -0.16631633506577717,
      "p_value": 0.2386,
      "significatif": false,
      "oppchovec": 4.223736113840413
    },
    "Carbini": {
      "cluster": "Non significatif",
      "lisa_I": 0.04538235802554797,
      "p_value": 0.2006,
      "significatif": false,
      "oppchovec": 4.852889883358413
    },
    "Calacuccia": {
      "cluster": "Non significatif",
      "lisa_I": 0.01980899633190399,
      "p_value": 0.3568,
      "significatif": false,
      "oppchovec": 5.2412032032547735
    },
    "Ficaja": {
      "cluster": "Non significatif",
      "lisa_I": 0.5646223990282471,
      "p_value": 0.1536,
      "significatif": false,
      "oppchovec": 3.1099164045683008
    },
    "Ortale": {
      "cluster": "Non significatif",
      "lisa_I": -0.17926954459821864,
      "p_value": 0.3029,
      "significatif": false,
      "oppchovec": 6.202517949468433
    },
    "Patrimonio": {
      "cluster": "Non significatif",
      "lisa_I": 0.35650096005854054,
      "p_value": 0.0195,
      "significatif": false,
      "oppchovec": 5.59783077063547
    },
    "Casalta": {
      "cluster": "Non significatif",
      "lisa_I": 0.49579265748975687,
      "p_value": 0.0541,
      "significatif": false,
      "oppchovec": 6.056497296939388
    },
    "Farinole": {
      "cluster": "Non significatif",
      "lisa_I": 0.5878908229409188,
      "p_value": 0.0248,
      "significatif": false,
      "oppchovec": 6.021317555963962
    },
    "Ghisoni": {
      "cluster": "Non significatif",
      "lisa_I": 0.3276036255989425,
      "p_value": 0.0216,
      "significatif": false,
      "oppchovec": 4.463725252742945
    },
    "Sermano": {
      "cluster": "Non significatif",
      "lisa_I": 0.3566007130817983,
      "p_value": 0.26,
      "significatif": false,
      "oppchovec": 7.040145915363133
    },
    "Altagène": {
      "cluster": "Non significatif",
      "lisa_I": -0.19252561092654893,
      "p_value": 0.0123,
      "significatif": false,
      "oppchovec": 5.335695600454647
    },
    "Sainte-Lucie-de-Tallano": {
      "cluster": "Non significatif",
      "lisa_I": 0.24151866442902253,
      "p_value": 0.0673,
      "significatif": false,
      "oppchovec": 4.467537871533139
    },
    "Tavera": {
      "cluster": "Non significatif",
      "lisa_I": 0.01627234508033919,
      "p_value": 0.4775,
      "significatif": false,
      "oppchovec": 4.35033647940065
    },
    "Belgodère": {
      "cluster": "Non significatif",
      "lisa_I": 0.23745481176994754,
      "p_value": 0.1023,
      "significatif": false,
      "oppchovec": 5.669275434307406
    },
    "Chisa": {
      "cluster": "Non significatif",
      "lisa_I": -0.03709658953268258,
      "p_value": 0.335,
      "significatif": false,
      "oppchovec": 4.714590832025215
    },
    "Fozzano": {
      "cluster": "Non significatif",
      "lisa_I": 0.3484495959185137,
      "p_value": 0.1036,
      "significatif": false,
      "oppchovec": 4.06814908372114
    },
    "Zévaco": {
      "cluster": "Non significatif",
      "lisa_I": 0.3254218234619223,
      "p_value": 0.3205,
      "significatif": false,
      "oppchovec": 2.6618441184240647
    },
    "Piobetta": {
      "cluster": "Non significatif",
      "lisa_I": 0.46202081516490656,
      "p_value": 0.0591,
      "significatif": false,
      "oppchovec": 3.998347833588829
    },
    "San-Giovanni-di-Moriani": {
      "cluster": "Non significatif",
      "lisa_I": 0.011074034867703945,
      "p_value": 0.3426,
      "significatif": false,
      "oppchovec": 4.945851611510118
    },
    "Sarrola-Carcopino": {
      "cluster": "HH (High-High)",
      "lisa_I": 2.123078432032612,
      "p_value": 0.0007,
      "significatif": true,
      "oppchovec": 7.23341956537719
    },
    "Castello-di-Rostino": {
      "cluster": "Non significatif",
      "lisa_I": 0.09900061464067456,
      "p_value": 0.243,
      "significatif": false,
      "oppchovec": 4.553412431616662
    },
    "Lugo-di-Nazza": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 0.9886620487966298,
      "p_value": 0.0016,
      "significatif": true,
      "oppchovec": 3.8387080935797164
    },
    "Saliceto": {
      "cluster": "HL (High-Low)",
      "lisa_I": -0.33549305250485634,
      "p_value": 0.0004,
      "significatif": true,
      "oppchovec": 5.395699939988611
    },
    "Sorbo-Ocagnano": {
      "cluster": "Non significatif",
      "lisa_I": 0.1420601948517457,
      "p_value": 0.2019,
      "significatif": false,
      "oppchovec": 5.630772204198601
    },
    "Soccia": {
      "cluster": "Non significatif",
      "lisa_I": 0.08499204988708746,
      "p_value": 0.2478,
      "significatif": false,
      "oppchovec": 4.612490622733588
    },
    "Rusio": {
      "cluster": "Non significatif",
      "lisa_I": 0.38807019475334914,
      "p_value": 0.0254,
      "significatif": false,
      "oppchovec": 4.329858559170208
    },
    "Sisco": {
      "cluster": "Non significatif",
      "lisa_I": 1.377255329274119,
      "p_value": 0.0166,
      "significatif": false,
      "oppchovec": 7.179379905533168
    },
    "Valle-di-Rostino": {
      "cluster": "Non significatif",
      "lisa_I": 0.21616635715527863,
      "p_value": 0.063,
      "significatif": false,
      "oppchovec": 4.541126462524339
    },
    "Albitreccia": {
      "cluster": "Non significatif",
      "lisa_I": 1.5049679877106035,
      "p_value": 0.0181,
      "significatif": false,
      "oppchovec": 7.4060253009145285
    },
    "Ciamannacce": {
      "cluster": "Non significatif",
      "lisa_I": -0.34456404396838186,
      "p_value": 0.3175,
      "significatif": false,
      "oppchovec": 7.420575171799284
    },
    "Corrano": {
      "cluster": "Non significatif",
      "lisa_I": 0.4981759589424843,
      "p_value": 0.1506,
      "significatif": false,
      "oppchovec": 3.340581276824569
    },
    "Île-Rousse": {
      "cluster": "Non significatif",
      "lisa_I": -0.5455179878763607,
      "p_value": 0.1046,
      "significatif": false,
      "oppchovec": 3.563909293884629
    },
    "Olmi-Cappella": {
      "cluster": "Non significatif",
      "lisa_I": -0.060788522732238844,
      "p_value": 0.0851,
      "significatif": false,
      "oppchovec": 4.888530143983781
    },
    "Penta-di-Casinca": {
      "cluster": "Non significatif",
      "lisa_I": 0.20410248199865227,
      "p_value": 0.0848,
      "significatif": false,
      "oppchovec": 5.528667384791288
    },
    "Novale": {
      "cluster": "Non significatif",
      "lisa_I": 0.15846782178175164,
      "p_value": 0.3185,
      "significatif": false,
      "oppchovec": 3.903853840229195
    },
    "Olmeta-di-Capocorso": {
      "cluster": "LH (Low-High)",
      "lisa_I": -1.3337929840435097,
      "p_value": 0.0058,
      "significatif": true,
      "oppchovec": 3.3743863830469314
    },
    "Ortiporio": {
      "cluster": "Non significatif",
      "lisa_I": 0.3218158665259767,
      "p_value": 0.1179,
      "significatif": false,
      "oppchovec": 4.087730323523772
    },
    "Piève": {
      "cluster": "Non significatif",
      "lisa_I": -0.022958509072640625,
      "p_value": 0.4058,
      "significatif": false,
      "oppchovec": 4.660055411227869
    },
    "Prato-di-Giovellina": {
      "cluster": "Non significatif",
      "lisa_I": 0.3380302457459393,
      "p_value": 0.2015,
      "significatif": false,
      "oppchovec": 6.452099547252052
    },
    "Tarrano": {
      "cluster": "Non significatif",
      "lisa_I": 0.24619927258072183,
      "p_value": 0.0751,
      "significatif": false,
      "oppchovec": 4.435982474718512
    },
    "Tomino": {
      "cluster": "Non significatif",
      "lisa_I": -0.010344552638682862,
      "p_value": 0.3298,
      "significatif": false,
      "oppchovec": 5.113729658624462
    },
    "Zalana": {
      "cluster": "Non significatif",
      "lisa_I": -0.014246683559045674,
      "p_value": 0.2341,
      "significatif": false,
      "oppchovec": 4.967154265344837
    },
    "Guitera-les-Bains": {
      "cluster": "Non significatif",
      "lisa_I": 0.25524735985683256,
      "p_value": 0.1813,
      "significatif": false,
      "oppchovec": 4.0696024608730035
    },
    "Poggiolo": {
      "cluster": "Non significatif",
      "lisa_I": 0.14835986693017997,
      "p_value": 0.2607,
      "significatif": false,
      "oppchovec": 4.248901446369008
    },
    "Canavaggia": {
      "cluster": "Non significatif",
      "lisa_I": -0.06989667208932768,
      "p_value": 0.3354,
      "significatif": false,
      "oppchovec": 4.4355943124512
    },
    "Riventosa": {
      "cluster": "Non significatif",
      "lisa_I": 0.03357075548809836,
      "p_value": 0.3979,
      "significatif": false,
      "oppchovec": 5.545057801413867
    },
    "Santa-Lucia-di-Mercurio": {
      "cluster": "Non significatif",
      "lisa_I": 0.30051987705688193,
      "p_value": 0.1698,
      "significatif": false,
      "oppchovec": 6.119480934823206
    },
    "Alata": {
      "cluster": "HH (High-High)",
      "lisa_I": 4.438459855500465,
      "p_value": 0.0008,
      "significatif": true,
      "oppchovec": 9.51606712235246
    },
    "Campana": {
      "cluster": "Non significatif",
      "lisa_I": 0.42206484644487274,
      "p_value": 0.0483,
      "significatif": false,
      "oppchovec": 4.1385373701232195
    },
    "Sant'Andréa-di-Cotone": {
      "cluster": "Non significatif",
      "lisa_I": 0.04456479375105532,
      "p_value": 0.1866,
      "significatif": false,
      "oppchovec": 5.2087197290610945
    },
    "Appietto": {
      "cluster": "HH (High-High)",
      "lisa_I": 4.577706208205099,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 8.875507859247785
    },
    "Santa-Maria-Siché": {
      "cluster": "Non significatif",
      "lisa_I": -0.0847270721497727,
      "p_value": 0.365,
      "significatif": false,
      "oppchovec": 5.818438240578163
    },
    "Zigliara": {
      "cluster": "Non significatif",
      "lisa_I": -0.055696192939717115,
      "p_value": 0.2924,
      "significatif": false,
      "oppchovec": 5.37714103618497
    },
    "Meria": {
      "cluster": "Non significatif",
      "lisa_I": -0.005723458923335792,
      "p_value": 0.4772,
      "significatif": false,
      "oppchovec": 5.254929378868281
    },
    "Pietracorbara": {
      "cluster": "Non significatif",
      "lisa_I": 0.29754490789636784,
      "p_value": 0.2595,
      "significatif": false,
      "oppchovec": 6.701873669419718
    },
    "Pietroso": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.248945521637153,
      "p_value": 0.0004,
      "significatif": true,
      "oppchovec": 3.7223929845988253
    },
    "Pigna": {
      "cluster": "Non significatif",
      "lisa_I": -0.33888947109408396,
      "p_value": 0.2133,
      "significatif": false,
      "oppchovec": 3.581386963046262
    },
    "Guagno": {
      "cluster": "Non significatif",
      "lisa_I": 0.5872355263155432,
      "p_value": 0.0427,
      "significatif": false,
      "oppchovec": 3.8258524086912575
    },
    "Sotta": {
      "cluster": "Non significatif",
      "lisa_I": -0.20343908207925598,
      "p_value": 0.1858,
      "significatif": false,
      "oppchovec": 5.818981711975645
    },
    "Ampriani": {
      "cluster": "Non significatif",
      "lisa_I": -0.030952646602850346,
      "p_value": 0.4219,
      "significatif": false,
      "oppchovec": 5.4966239920769775
    },
    "Asco": {
      "cluster": "Non significatif",
      "lisa_I": 0.3985660760950763,
      "p_value": 0.1072,
      "significatif": false,
      "oppchovec": 6.119906000958288
    },
    "Lento": {
      "cluster": "Non significatif",
      "lisa_I": -0.40227325869542024,
      "p_value": 0.083,
      "significatif": false,
      "oppchovec": 6.046341058463849
    },
    "Omessa": {
      "cluster": "Non significatif",
      "lisa_I": 0.02769120210598664,
      "p_value": 0.2635,
      "significatif": false,
      "oppchovec": 5.19030874543321
    },
    "Pietricaggio": {
      "cluster": "Non significatif",
      "lisa_I": 1.2088154985785386,
      "p_value": 0.0706,
      "significatif": false,
      "oppchovec": 2.123353283954412
    },
    "Ville-di-Pietrabugno": {
      "cluster": "Non significatif",
      "lisa_I": 1.81957912657834,
      "p_value": 0.0528,
      "significatif": false,
      "oppchovec": 8.806515907957186
    },
    "Loreto-di-Casinca": {
      "cluster": "Non significatif",
      "lisa_I": -0.0015405443888352503,
      "p_value": 0.4915,
      "significatif": false,
      "oppchovec": 5.819294291667067
    },
    "Venaco": {
      "cluster": "Non significatif",
      "lisa_I": 0.04350770130571864,
      "p_value": 0.4179,
      "significatif": false,
      "oppchovec": 5.894465991688205
    },
    "Casalabriva": {
      "cluster": "Non significatif",
      "lisa_I": 0.06877834479635181,
      "p_value": 0.4348,
      "significatif": false,
      "oppchovec": 3.759343352032926
    },
    "Calvi": {
      "cluster": "Non significatif",
      "lisa_I": -0.18013495215883404,
      "p_value": 0.4089,
      "significatif": false,
      "oppchovec": 2.1370825516629006
    },
    "Campitello": {
      "cluster": "Non significatif",
      "lisa_I": -0.043813381044800585,
      "p_value": 0.4421,
      "significatif": false,
      "oppchovec": 3.86020489492053
    },
    "Castifao": {
      "cluster": "Non significatif",
      "lisa_I": -0.08349800512501741,
      "p_value": 0.1425,
      "significatif": false,
      "oppchovec": 4.771766481009893
    },
    "Costa": {
      "cluster": "Non significatif",
      "lisa_I": 0.37566760221005957,
      "p_value": 0.1327,
      "significatif": false,
      "oppchovec": 6.183262434844124
    },
    "Lama": {
      "cluster": "Non significatif",
      "lisa_I": -0.045345232984046274,
      "p_value": 0.2697,
      "significatif": false,
      "oppchovec": 4.775609912694057
    },
    "Ocana": {
      "cluster": "HH (High-High)",
      "lisa_I": 1.66929059810256,
      "p_value": 0.0002,
      "significatif": true,
      "oppchovec": 6.484635091652988
    },
    "Bisinchi": {
      "cluster": "Non significatif",
      "lisa_I": 0.1726218823181843,
      "p_value": 0.1569,
      "significatif": false,
      "oppchovec": 4.429659861867085
    },
    "Morsiglia": {
      "cluster": "Non significatif",
      "lisa_I": 0.2150911687882337,
      "p_value": 0.3482,
      "significatif": false,
      "oppchovec": 3.164537627122874
    },
    "Santa-Maria-Figaniella": {
      "cluster": "Non significatif",
      "lisa_I": 1.2467532897600786,
      "p_value": 0.0108,
      "significatif": false,
      "oppchovec": 3.0951844063599037
    },
    "Perelli": {
      "cluster": "Non significatif",
      "lisa_I": 1.0501682482112096,
      "p_value": 0.0362,
      "significatif": false,
      "oppchovec": 2.9304150034150367
    },
    "Polveroso": {
      "cluster": "Non significatif",
      "lisa_I": 0.7532504787053781,
      "p_value": 0.0811,
      "significatif": false,
      "oppchovec": 3.121455046174196
    },
    "Zilia": {
      "cluster": "Non significatif",
      "lisa_I": 0.1937942731510923,
      "p_value": 0.2257,
      "significatif": false,
      "oppchovec": 4.151469155416341
    },
    "Casevecchie": {
      "cluster": "LL (Low-Low)",
      "lisa_I": 1.568785257727645,
      "p_value": 0.0001,
      "significatif": true,
      "oppchovec": 3.6572213982565636
    },
    "Galéria": {
      "cluster": "Non significatif",
      "lisa_I": -0.3857320175563393,
      "p_value": 0.0812,
      "significatif": false,
      "oppchovec": 6.008318660237269
    },
    "Lavatoggio": {
      "cluster": "Non significatif",
      "lisa_I": 0.5100790954447978,
      "p_value": 0.2014,
      "significatif": false,
      "oppchovec": 2.897028195780183
    },
    "Moltifao": {
      "cluster": "Non significatif",
      "lisa_I": 0.49023507409044426,
      "p_value": 0.2245,
      "significatif": false,
      "oppchovec": 7.295833625376201
    },
    "Piazzali": {
      "cluster": "Non significatif",
      "lisa_I": 0.21101628283809878,
      "p_value": 0.0417,
      "significatif": false,
      "oppchovec": 4.60376194645294
    },
    "Rutali": {
      "cluster": "Non significatif",
      "lisa_I": 0.4027574769499744,
      "p_value": 0.1161,
      "significatif": false,
      "oppchovec": 6.179916232235946
    },
    "San-Martino-di-Lota": {
      "cluster": "HH (High-High)",
      "lisa_I": 2.5445249733742563,
      "p_value": 0.0073,
      "significatif": true,
      "oppchovec": 8.439994967333362
    },
    "Piedipartino": {
      "cluster": "Non significatif",
      "lisa_I": 0.3925336663759766,
      "p_value": 0.0459,
      "significatif": false,
      "oppchovec": 4.210041595644225
    },
    "Alzi": {
      "cluster": "Non significatif",
      "lisa_I": 0.0828083598965449,
      "p_value": 0.3674,
      "significatif": false,
      "oppchovec": 5.947058301512471
    },
    "Avapessa": {
      "cluster": "Non significatif",
      "lisa_I": 0.7032202008722084,
      "p_value": 0.1535,
      "significatif": false,
      "oppchovec": 2.6008252429675016
    },
    "Occhiatana": {
      "cluster": "Non significatif",
      "lisa_I": 0.6391321984891555,
      "p_value": 0.1503,
      "significatif": false,
      "oppchovec": 7.134944632410447
    },
    "Évisa": {
      "cluster": "Non significatif",
      "lisa_I": 0.7915637467084334,
      "p_value": 0.0721,
      "significatif": false,
      "oppchovec": 3.1077635271313477
    },
    "Moncale": {
      "cluster": "Non significatif",
      "lisa_I": -0.40896068589562085,
      "p_value": 0.0645,
      "significatif": false,
      "oppchovec": 5.9788736673786875
    },
    "Vivario": {
      "cluster": "Non significatif",
      "lisa_I": 0.28451824941471976,
      "p_value": 0.1228,
      "significatif": false,
      "oppchovec": 4.17833376878785
    }
  }
};
