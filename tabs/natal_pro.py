import json
import pandas as pd
import streamlit as st
from tabs import natal
from utils.astro import split_sign_degree, format_degree, get_sign, get_aspects, get_aspect_grid, detect_special_patterns
from utils.messages_loader import get_summary_keyword

HOUSE_SYSTEM_LABELS=natal.HOUSE_SYSTEM_LABELS
PLANETS=[('太陽','sun','本質'),('月','moon','感情'),('水星','mercury','思考'),('金星','venus','愛・好み'),('火星','mars','行動'),('木星','jupiter','発展'),('土星','saturn','課題'),('天王星','uranus','個性'),('海王星','neptune','直感'),('冥王星','pluto','変容')]

def show(container, info):
    with container:
        unknown=info.get('time_unknown',False)
        hsys=info.get('house_system','P')
        _,longs,_,_,_,_,_,_,houses,_=natal._cached_calc(info['birthday'].isoformat(),int(info['birth_hour']),int(info['birth_minute']),info['tz_offset'],info['lat'],info['lon'],hsys)
        solar=[(int(longs['太陽']//30)*30+i*30)%360 for i in range(12)]
        display_houses=solar if unknown else houses
        # ASC is calculated separately because the first cusp is not always ASC.
        import datetime, swisseph as swe
        dt=datetime.datetime.combine(info['birthday'],datetime.time(int(info['birth_hour']),int(info['birth_minute'])))-datetime.timedelta(hours=info['tz_offset'])
        _,ascmc=swe.houses(swe.julday(dt.year,dt.month,dt.day,dt.hour+dt.minute/60),info['lat'],info['lon'],hsys.encode('ascii'))
        asc=ascmc[0]
        rows=[]
        if not unknown: rows.append({'天体':'ASC','星座':get_sign(asc),'度数':format_degree(asc%30),'ハウス':'—'})
        for jp,en,label in PLANETS:
            sign,deg=split_sign_degree(longs[jp])
            rows.append({'天体':jp,'星座':sign,'度数':format_degree(deg),'ハウス':str(natal.get_house_num(longs[jp],display_houses))})
        if unknown: st.caption('出生時刻不明：正午を仮定。月は参考値、ハウスはソーラーチャート。')
        left,right=st.columns(2)
        with left:
            st.subheader('ホロスコープ')
            st.image(natal._cached_chart(json.dumps(longs),json.dumps(houses),unknown),use_container_width=True)
        with right:
            st.subheader('天体配置')
            st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True,height=420)
        st.subheader('鑑定キーワード')
        if not unknown:
            st.write('**第一印象：** '+str(get_summary_keyword('asc',get_sign(asc)) or ''))
        for jp,en,label in PLANETS[:5]:
            sign,_=split_sign_degree(longs[jp])
            st.write(f'**{jp}（{label}）：** {get_summary_keyword(en,sign) or ""}')
        with st.expander('アスペクト一覧・グリッド'):
            order,cells=get_aspect_grid(longs,exclude_moon=unknown)
            symbols={'コンジャンクション':'☌','セクスタイル':'⚹','スクエア':'□','トライン':'△','オポジション':'☍'}
            st.dataframe(pd.DataFrame([[f"{symbols.get(c['type'],c['type'])} {c['orb']:.1f}°" if (c:=cells.get((p,q))) else '' for p in order[:-1]] for q in order[1:]],index=order[1:],columns=order[:-1]),use_container_width=True)
            outer={'天王星','海王星','冥王星'}
            for a in get_aspects(longs,exclude_moon=unknown):
                if a['p1'] in outer and a['p2'] in outer: continue
                st.markdown(f"**{a['p1']} × {a['p2']}：{a['type']}**")
                st.write(natal.get_aspect_message(a['p1'],a['p2'],a['type']))
        with st.expander('特別な天体配置'):
            patterns=detect_special_patterns(longs,exclude_moon=unknown)
            for key,label in [('natal_grand_trine','グランドトライン'),('natal_grand_cross','グランドクロス')]:
                for p in patterns[key]: st.write(label+'：'+'・'.join(p['planets']))
            if not patterns['natal_grand_trine'] and not patterns['natal_grand_cross']: st.write('該当なし')
        with st.expander('ハウス別解釈'):
            for jp,en,label in PLANETS:
                if unknown and jp=='太陽': continue
                h=natal.get_house_num(longs[jp],display_houses)
                st.markdown(f'**{jp}：第{h}ハウス**')
                st.write(natal.get_house_planet_message(h,jp))
        with st.expander('詳細鑑定メッセージ'):
            if not unknown: st.write(natal.get_asc_message(get_sign(asc)))
            for jp,en,label in PLANETS:
                sign,_=split_sign_degree(longs[jp])
                st.markdown(f'**{jp}（{label}）：{sign}**')
                st.write(getattr(natal,f'get_{en}_message')(sign))
