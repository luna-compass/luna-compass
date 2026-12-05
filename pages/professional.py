import datetime
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
from tabs import natal_pro, transit, compatibility, numerology, cards, guide, shichusuimei, kotoshi_unsei

st.set_page_config(page_title='Luna 対面鑑定', page_icon='🌙', layout='wide')
st.markdown('''<style>
.block-container {padding-top: 2rem; max-width: 1200px;}
@media(max-width:768px){.block-container{padding: 1rem;}}
</style>''', unsafe_allow_html=True)
st.title('🌙 Luna 占星術')
st.caption('対面鑑定専用')
with st.expander('お客様の基本情報', expanded='pro_info' not in st.session_state):
    with st.form('pro_form'):
        a,b=st.columns(2)
        name=a.text_input('お名前')
        birthday=b.date_input('生年月日', datetime.date(1990,1,1), min_value=datetime.date(1800,1,1), max_value=datetime.date.today())
        unknown=st.checkbox('出生時刻不明')
        a,b=st.columns(2)
        hour=a.number_input('出生時（時）',0,23,12)
        minute=b.number_input('出生時（分）',0,59,0)
        cities=pd.read_csv('cities.csv')
        city=st.selectbox('出生地',cities['city'],index=int(cities.index[cities['city']=='東京'][0]) if '東京' in cities['city'].values else 0)
        tz=st.radio('タイムゾーン',['日本（JST）','世界時（UTC）'],horizontal=True)
        hsys=st.selectbox('ハウス方式',list(natal_pro.HOUSE_SYSTEM_LABELS),format_func=natal_pro.HOUSE_SYSTEM_LABELS.get)
        if st.form_submit_button('鑑定開始',type='primary',use_container_width=True):
            row=cities[cities['city']==city].iloc[0]
            st.session_state['pro_info']=dict(name=name,birthday=birthday,birth_hour=12 if unknown else hour,birth_minute=0 if unknown else minute,tz_offset=9 if tz.startswith('日本') else 0,lat=float(row['lat']),lon=float(row['lon']),mode='別の人を占う',time_unknown=unknown,house_system=hsys)
            st.session_state.pop('pro_shichu_gender', None)
            st.session_state.pop('pro_kotoshi_gender', None)
info=st.session_state.get('pro_info')
if info:
    st.caption(f"鑑定対象：{info['name'] or 'お客様'} ／ {info['birthday']} ／ "+('出生時刻不明' if info['time_unknown'] else f"{info['birth_hour']:02d}:{info['birth_minute']:02d}"))
choice=st.radio('占術',['出生図','トランジット','相性','四柱推命','今年の運勢','数秘術','カード','詳細説明'],horizontal=True,key='pro_choice')
area=st.container()
if choice=='出生図':
    if info: natal_pro.show(area,info)
    else: st.info('基本情報を入力して鑑定開始を押してください。')
elif choice=='相性': compatibility.show(area)
elif choice=='カード':
    with area:
        a,b,c,d=st.tabs(['1枚引き','3枚引き','ケルト十字','ホロスコープ'])
        cards.show_single(a); cards.show_three(b); cards.show_celtic(c); cards.show_horoscope_spread(d)
elif choice=='詳細説明': guide.show(area)
elif info:
    if choice=='トランジット': transit.show(area,info)
    elif choice=='四柱推命':
        with area: shichusuimei.show_direct(info)
    elif choice=='今年の運勢':
        with area: kotoshi_unsei.show_direct(info)
    else: numerology.show(area,info)
else: st.info('基本情報を入力して鑑定開始を押してください。')
