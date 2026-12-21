"""Screening of every unique record from the 8 December 2026 OpenAlex search (openalex_records.py).

Categories
  OCT    already in the October 2026 screening log (Table S5 No.); outcome carried over, not re-counted
  TA     excluded at title/abstract (reason)
  NR     report sought, not retrieved (no DOI or open full text linked from the record, or the link failed)
  FT     full text / full record assessed (outcome)
Any record not listed explicitly is excluded at title/abstract as 'not a GIS multicriteria apiary site-suitability
study' (topics: honey and wax chemistry, pathogens and pests, hornets, beekeeping practice and economics, other taxa,
unrelated land-use studies). Every such title was read from the API response on 8 December 2026."""
import collections
import openalex_records as o

OCT = {
 "10.3390/insects15020091": 1, "10.1016/j.apgeog.2023.102951": 2, "10.1007/s41748-025-00860-3": 3,
 "10.1371/journal.pone.0335784": 4, "10.1007/s13592-020-00736-7": 5, "10.5194/isprs-annals-iv-4-w4-345-2017": 6,
 "10.1080/00218839.2020.1718341": 7, "10.2478/jas-2020-0020": 9, "10.1007/978-94-007-0671-2_13": 10,
 "10.3923/rjasci.2010.242.253": 11, "10.3390/insects17060566": 12, "10.1016/j.ecoinf.2025.103082": 13,
 "t:aptitud de la región amazonas para el desarrollo de apicultura y su distribución futura bajo escenarios": 13,
 "10.3390/land12101900": 14, "10.62430/rtb20262412147": 15, "10.31467/uluaricilik.1245078": 16,
 "10.26650/jgeog2022-894419": 17, "10.31467/uluaricilik.1358531": 18, "10.31467/uluaricilik.1355161": 19,
 "10.17700/jai.2015.6.2.189": 21, "t:identifying possible regions for using modified beehives in saudi arabia using a geographical information system (gis)": 22,
 "t:a suitability map for keeping honey bees under harsh environmental conditions using geographical information system": 23,
 "10.1016/j.sjbs.2017.01.062": 24, "t:apicultural site zonation using gis and multi-criteria decision analysis": 25,
 "10.14681/apcrs.2020.0002": 27, "10.7764/rcia.v44i2.1712": 29,
 "t:a study of range suitability model for apiculture by using gis (case study: taleghan rangelands)": 30,
 "10.22111/gdij.2019.4586": 33, "t:gis-based optimal localisation of beekeeping in rural kenya": 40,
 "t:gis based analysis to support the beekeeping planning": 41,
 "t:cbs tabanlı ahp yöntemi kullanılarak ardahan ilinde arıcılık potansiyeli taşıyan alanların belirlenmesi": 42,
 "10.29244/j-siltrop.7.3.s50-s57": 43, "10.31467/uluaricilik.1797206": 44, "10.3390/biology15232167": 45,
 "10.1016/j.ecoinf.2024.102530": 46, "10.4001/003.029.0405": 47, "10.1590/0001-3765201420130278": 48,
 "10.17474/artvinofd.486880": 50, "10.2478/jas-2019-0015": 51, "10.2478/jas-2020-0011": 52,
 "10.1016/j.ecoinf.2023.102362": 58, "10.1016/j.ecoinf.2025.103015": 61, "10.3390/ijgi14020047": 62,
 "10.3390/insects16030289": 63, "10.5194/egusphere-egu26-16057": 64,
}
NM = "Excluded at title/abstract: no criterion weights derived (species-distribution, machine-learning, fuzzy-inference, survival, proximity or other non-weighted model)"
OT = "Excluded at title/abstract: not an apiary site-suitability study"
TA = {
 "10.1016/j.ecolmodel.2026.111776": NM, "10.1016/j.ecoinf.2025.103296": NM, "10.1093/jee/toz002": NM,
 "10.13023/etd.2019.098": NM, "10.1109/rpic.2019.8882180": NM, "10.1371/journal.pone.0099268": NM,
 "10.1073/pnas.1603481113": NM, "10.1002/ece3.11300": NM, "10.1002/ece3.73842": NM, "10.1111/jen.70102": NM,
 "10.1007/s10841-025-00660-0": NM, "10.1007/s11356-026-37614-1": NM, "10.32645/13906925.1337": NM,
 "t:türki̇ye'de bal arilarinin potansi̇yel dağiliminin modellenmesi̇ ve": NM, "10.2478/rtuect-2020-0006": NM,
 "10.3832/efor0432-0040095": NM, "10.3390/land12020430": NM, "10.5194/egusphere-egu24-20020": OT,
 "t:detection of apiary sites from remote imagery": OT, "10.5281/zenodo.24333990": "Excluded at title/abstract: data set record",
 "10.5281/zenodo.24199037": "Excluded at title/abstract: data set record", "10.5281/zenodo.24322277": "Excluded at title/abstract: data set record",
 "10.5281/zenodo.23490044": "Excluded at title/abstract: data set of the present study",
}
NR = "Excluded: full text not obtained (no DOI or open full text linked from the record)"
FT = {
 "10.1108/ijccsm-10-2024-0191": "Pooled (Mengistu et al., 2025)",
 "10.56557/jobari/2024/v30i18589": "Pooled (Bareke et al., 2024)",
 "10.5897/ajar10.1037": "Excluded: no numeric criterion weights printed",
 "10.5141/jee.26.043": "Excluded: no criterion weights derived",
 "10.55627/pbulletin.004.01.1339": "Excluded: no numeric criterion weights printed",
 "10.26240/heal.ntua.31129": "Excluded: scenario weight sets only",
 "10.53989/bu.ge.v7i2.7": NR, "10.4314/jasem.v17i3.9": NR,
 "t:an approach for rangeland suitability analysis to apiculture planning in gharah aghach region, isfahan-iran": NR,
 "t:the classification of lar rangeland suitability for apiculture by geographic information system (gis)": NR,
 "t:study on spatial suitability and economic evaluation of beekeeping in arasbaran region and beekeepers problems": NR,
 "t:multicriteria analysis applied to beekeeping : indicators of bioeconomic suitability and sustainability in the pampa biome": NR,
 "t:locating suitable zones for beekeeping in selangor malaysia": NR,
 "t:mapping mine reclamation areas to introduce beekeeping programs": NR,
 "t:evaluasi multi-kriteria untuk kesesuaian lahan budidaya lebah madu di kabupaten cianjur": NR,
 "t:xorazm viloyatida asalarichilik oziqa bazasi va agro kimyoviy xavf omillarini geoinformatsion modellashtirish": NR,
 "t:gis texnologiyalari asosida asalari uyalarini hududiy joylashtirish": NR,
 "t:application of gis in potential beekeeping assessment: case study of": NR,
 "t:spatial multicriteria decision analysis to potential beekeeping assessment": NR,
 "t:evaluación mullticriterio en sig del potencial de explotación apícola": NR,
 "t:ordenamento apícola com recurso a metodologias sig": NR, "t:desenvolvimento de metodologia sig para ordenamento apícola": NR,
 "t:desenvolvimento de uma metodologia sig para ordenamento apícola": NR,
 "t:importância do ordenamento apícola com recurso a metodologias sig": NR,
 "t:apicultura assistida por um sistema de informações geográficas (sig)": NR,
 "t:coğrafi bilgi sistemleri ile uygun arıcılık yerlerinin belirlenmesi": NR,
 "10.11606/d.8.2010.tde-02022010-144613": NR,
 "t:mapeamento e caracterização ambiental das áreas apícolas dos municípios de mucajaí e cantá do estado de roraima": NR,
}


def match(d, k):
    if k in d:
        return d[k]
    for kk, v in d.items():
        if kk.startswith("t:") and k.startswith("t:") and (k.startswith(kk[:60]) or kk.startswith(k[:60])):
            return v
    return None


def screen():
    recs = o.records(); uniq = {}
    for q, y, k in recs:
        uniq.setdefault(k, (y, q))
    out = {}
    for k in uniq:
        if match(OCT, k) is not None:
            out[k] = ("OCT", f"In October log (Table S5 No. {match(OCT, k)})")
        elif match(FT, k) is not None:
            v = match(FT, k); out[k] = ("NR" if v == NR else "FT", v)
        elif match(TA, k) is not None:
            out[k] = ("TA", match(TA, k))
        else:
            out[k] = ("TA", OT)
    return recs, uniq, out


if __name__ == "__main__":
    recs, uniq, out = screen()
    c = collections.Counter(v[0] for v in out.values())
    print("records", len(recs), "unique", len(uniq), "duplicates", len(recs) - len(uniq))
    print(c)
    print(collections.Counter(v[1] for v in out.values() if v[0] in ("TA",)))
    print(collections.Counter(v[1] for v in out.values() if v[0] in ("FT", "NR")))
    octn = sorted({match(OCT, k) for k in uniq if match(OCT, k)})
    print("distinct October entries matched", len(octn), octn)
    # sanity: every explicit key exists
    for d, nm in ((OCT, "OCT"), (TA, "TA"), (FT, "FT")):
        miss = [k for k in d if not any(kk == k or (k.startswith("t:") and kk.startswith(k[:60])) for kk in uniq)]
        if miss: print(nm, "keys not found:", miss)
