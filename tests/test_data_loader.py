import pandas as pd

from src.data_loader import (
    LONELINESS_SPEC,
    _classify_gender,
    _parse_gender_age_sheet,
    _title_matches,
)


def test_parse_extracts_total_male_female(loneliness_sheet):
    rows = _parse_gender_age_sheet(
        loneliness_sheet, 2023, LONELINESS_SPEC.column_matchers
    )
    result = pd.DataFrame(rows, columns=["調査年", "性別", "年齢階級", "孤独感割合"])

    # 3つの性別ブロックが抽出される
    assert set(result["性別"].unique()) == {"総数", "男性", "女性"}

    def value(gender, age):
        r = result[(result["性別"] == gender) & (result["年齢階級"] == age)]
        return None if r.empty else r["孤独感割合"].iloc[0]

    # 孤独感割合＝しばしば＋時々
    assert value("総数", "全体") == 20.0
    assert value("総数", "20～29歳") == 30.0
    assert value("男性", "全体") == 20.0
    assert value("女性", "全体") == 25.0
    # 結合セルで性別ラベルが空欄の年齢行も性別を繰り越して抽出される
    assert value("男性", "16～19歳") == 16.0
    assert value("女性", "16～19歳") == 15.0


def test_parse_excludes_saikei_rows(loneliness_sheet):
    rows = _parse_gender_age_sheet(
        loneliness_sheet, 2023, LONELINESS_SPEC.column_matchers
    )
    ages = {age for _, _, age, _ in rows}
    # 「（再掲）20～64歳」は8区分に含まれないため除外される
    assert "20～64歳" not in ages
    assert all("再掲" not in age for age in ages)


def test_title_matches_pure_gender_age_only():
    # 純粋な「性×年齢階級別」表のみ一致する
    assert _title_matches("表1-2　性×年齢階級別の孤独感", ("孤独感",))
    assert _title_matches("第１－２表：性別，年齢階級別孤独感", ("孤独感",))
    # クロス集計表（配偶者・都市規模など）は除外される
    assert not _title_matches(
        "表1-3　性×年齢階級×配偶者の有無別の孤独感", ("孤独感",)
    )
    assert not _title_matches(
        "表1-25　都市規模別、性×年齢階級別、配偶者の有無別の孤独感", ("孤独感",)
    )
    # キーワード不一致
    assert not _title_matches("表2-2　性×年齢階級別の社会参加の状況", ("孤独感",))


def test_classify_gender_carries_forward():
    # 男女どちらも含む見出しでは現在の性別を維持
    assert _classify_gender("男女・年齢階級別", "総数") == "総数"
    assert _classify_gender("男性", "総数") == "男性"
    assert _classify_gender("女性／16～19歳", "男性") == "女性"
    # 性別マーカーの無い行は繰り越す
    assert _classify_gender("16～19歳", "男性") == "男性"
