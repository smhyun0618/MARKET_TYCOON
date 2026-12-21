import streamlit as st
import random
import pandas as pd
import altair as alt

st.set_page_config(page_title="MARKET TYCOON", page_icon="📈", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;800&family=Noto+Sans+KR:wght@400;500;700;900&display=swap');
html, body, [class*="css"] {font-family:'Noto Sans KR',sans-serif;}
.stApp {background:radial-gradient(circle at 85% 5%,#172d50 0,#0a1426 38%,#07101d 100%);color:#edf4ff;}
.block-container {padding-top:1.2rem;max-width:1500px;}
.hero {background:linear-gradient(120deg,#132d4d,#10203a 55%,#163c52);border:1px solid #315477;border-radius:22px;padding:24px 28px;margin-bottom:18px;box-shadow:0 16px 40px #0005;}
.kicker {color:#67d6e8;font-size:12px;font-weight:900;letter-spacing:.2em;}
.hero-title {font-family:Orbitron,sans-serif;font-size:clamp(30px,4vw,48px);font-weight:800;color:#fff;text-shadow:0 2px 5px #000;margin:7px 0;}
.hero-sub {color:#e2ebf7;font-size:14px;}
.panel {background:#0e1c2d;border:1px solid #294766;border-radius:16px;padding:16px 18px;margin:8px 0;}
.event {background:linear-gradient(110deg,#332a1a,#172337);border:1px solid #82613a;border-radius:14px;padding:15px 18px;}
.metric {background:linear-gradient(145deg,#13243a,#0d1b2c);border:1px solid #28415e;border-radius:15px;padding:14px;min-height:100px;}
.metric-label {font-size:12px;color:#c4d4e6;font-weight:700;}
.metric-value {font-family:Orbitron,sans-serif;font-size:23px;color:#fff;font-weight:700;margin-top:7px;text-shadow:0 2px 4px #000;}
.tag {display:inline-block;background:#173c51;color:#baf5ff;border:1px solid #2a6171;padding:4px 9px;border-radius:99px;font-size:11px;font-weight:800;margin-right:5px;}
.small {color:#c1d0e1;font-size:12px;}
.stApp p,.stApp label,.stApp li,.stApp [data-testid="stMarkdownContainer"] {color:#f1f5fc;}
.stApp h1,.stApp h2,.stApp h3,.stApp h4 {color:#fff;text-shadow:0 1px 3px #000;}
.stApp input,.stApp textarea,.stApp [data-baseweb="select"] * {color:#fff!important;background-color:#102238!important;}
.stApp svg text {fill:#fff!important;paint-order:stroke;stroke:rgba(0,0,0,.8);stroke-width:.6px;}
div.stButton>button {border-radius:10px;border:1px solid #3a6688;background:linear-gradient(100deg,#17618a,#168b91);color:white;font-weight:800;min-height:42px;}
div.stButton>button:hover {border-color:#7ce5ef;color:white;}
[data-testid="stSidebar"] {background:#081321;border-right:1px solid #203a55;}
[data-testid="stMetric"] {background:#112238;padding:10px;border:1px solid #29415c;border-radius:12px;}
hr {border-color:#29415c;}
</style>
""", unsafe_allow_html=True)

INDUSTRIES = {
    "테크·소프트웨어":{"price":120,"cost":58,"demand":95,"fixed":250,"desc":"기술력과 연구개발이 중요한 고성장 산업"},
    "식품·음료":{"price":55,"cost":25,"demand":150,"fixed":180,"desc":"안정적인 수요와 재고 관리가 중요한 산업"},
    "패션·라이프스타일":{"price":85,"cost":39,"demand":115,"fixed":210,"desc":"브랜드와 마케팅의 영향이 큰 산업"},
    "친환경 에너지":{"price":150,"cost":82,"demand":80,"fixed":300,"desc":"초기 비용은 크지만 장기 성장성이 있는 산업"}
}
RIVAL_NAMES = ["ORBIT GROUP","BLUEPEAK","ZENITH LABS"]
EVENTS = [
    ("경기 호황","소비 심리가 살아나 전체 시장 수요가 증가했습니다.",1.22,1.0),
    ("경기 침체","소비가 위축되어 시장 수요가 감소했습니다.",.78,1.0),
    ("원자재 가격 상승","공급망 불안으로 생산 원가가 상승했습니다.",1.0,1.25),
    ("원자재 가격 안정","원자재 공급이 안정되어 생산 부담이 줄었습니다.",1.0,.86),
    ("온라인 소비 확산","새로운 소비 흐름으로 시장의 관심이 높아졌습니다.",1.14,.98),
    ("기술 혁신","산업 전반의 생산성이 향상되고 있습니다.",1.10,.94),
    ("소비 트렌드 변화","소비자의 선호가 빠르게 바뀌고 있습니다.",.94,1.0)
]
UPGRADES = {
    "스마트 생산 시스템":{"cost":1800,"tech":5,"desc":"생산 원가 8% 절감"},
    "고급 데이터 분석":{"cost":2200,"tech":8,"desc":"시장 수요 예측 정확도 향상"},
    "차세대 제품 개발":{"cost":3000,"tech":12,"desc":"브랜드와 기술 경쟁력 강화"},
    "친환경 공정":{"cost":2500,"tech":7,"desc":"생산 효율과 브랜드 이미지 개선"}
}

def money(v):
    return f"₩{v:,.0f}M"

def init_game(name, industry, difficulty, seed):
    random.seed(seed)
    capital = {"쉬움":17000,"보통":13000,"어려움":10000}[difficulty]
    rivals = []
    for i,n in enumerate(RIVAL_NAMES):
        rivals.append({"name":n,"share":random.randint(8,15),"price":INDUSTRIES[industry]["price"]*random.uniform(.92,1.12),
                       "strength":random.randint(1,3),"value":random.randint(4500,8000)})
    st.session_state.game = {
        "name":name.strip() or "NOVA CORP","industry":industry,"difficulty":difficulty,"round":1,
        "cash":float(capital),"debt":0.0,"inventory":0.0,"brand":35.0,"tech":25.0,"share":8.0,
        "price":float(INDUSTRIES[industry]["price"]),"production":100.0,"marketing":500.0,"rnd":350.0,
        "history":[],"logs":["회사가 설립되었습니다. 시장을 분석하고 첫 전략을 세우세요."],
        "event":None,"event_text":"","event_demand":1.0,"event_cost":1.0,"game_over":False,
        "last_profit":0.0,"total_profit":0.0,"score":0,"rivals":rivals,"upgrades":[],
        "mission_done":[],"mission_reward":0,"pending_event":None,"news":[],"acquisitions":0
    }
    draw_event()

def draw_event():
    g=st.session_state.game
    e=random.choice(EVENTS)
    g["event"],g["event_text"],g["event_demand"],g["event_cost"]=e
    # Special decision event appears periodically.
    if g["round"] in (2,4,6,8,10) and random.random()<.8:
        choices = [
            {"title":"유명 인플루언서와 협업","desc":"마케팅 효과를 높이지만 비용이 듭니다.","cost":650,"brand":7,"tech":0,"demand":1.08},
            {"title":"공급업체와 장기 계약","desc":"계약금을 내고 다음 생산 원가를 낮춥니다.","cost":500,"brand":0,"tech":0,"cost_factor":.88},
            {"title":"직원 교육 프로그램","desc":"생산성 개선을 위해 교육에 투자합니다.","cost":450,"brand":0,"tech":5,"demand":1.0}
        ]
        g["pending_event"]={"title":"경영진 긴급 제안","desc":"이번 분기 특별 제안이 도착했습니다. 하나를 선택해 기업의 방향을 결정하세요.","choices":choices}
    else:
        g["pending_event"]=None

def company_value(g):
    return max(0,g["cash"]-g["debt"]+g["inventory"]*15+g["brand"]*42+g["tech"]*55+g["share"]*75+max(0,g["total_profit"])*.2)

def update_missions(g, revenue, profit):
    checks=[
        ("첫 흑자 달성",profit>0,500),
        ("브랜드 파워 50 달성",g["brand"]>=50,700),
        ("시장 점유율 15% 돌파",g["share"]>=15,900),
        ("기술력 45 달성",g["tech"]>=45,1000),
        ("분기 매출 10,000M 달성",revenue>=10000,1200)
    ]
    for title,ok,reward in checks:
        if ok and title not in g["mission_done"]:
            g["mission_done"].append(title)
            g["cash"]+=reward
            g["mission_reward"]+=reward
            g["logs"].insert(0,f"미션 달성: {title} · 보상 {money(reward)}")

def run_turn(price,production,marketing,rnd,loan):
    g=st.session_state.game
    cfg=INDUSTRIES[g["industry"]]
    g["cash"]+=loan
    g["debt"]+=loan
    price_factor=max(.38,min(1.65,(cfg["price"]/max(1,price))**.72))
    brand_factor=.72+g["brand"]/150
    tech_factor=.88+g["tech"]/220
    marketing_factor=1+min(.45,marketing/5000)
    demand=cfg["demand"]*price_factor*brand_factor*tech_factor*marketing_factor*g["event_demand"]
    demand*=random.uniform(.91,1.09)
    # Rival pressure: stronger rivals reduce the demand available to the player.
    rival_pressure=sum(r["share"] for r in g["rivals"])/100
    demand*=max(.68,1-rival_pressure*.30)
    available=g["inventory"]+production
    sold=min(available,demand)
    unsold=max(0,available-sold)
    unit_cost=cfg["cost"]*g["event_cost"]*max(.68,1-g["tech"]/550)
    if "스마트 생산 시스템" in g["upgrades"]: unit_cost*=.92
    if "친환경 공정" in g["upgrades"]: unit_cost*=.96
    revenue=sold*price
    variable_cost=production*unit_cost
    interest=g["debt"]*.012
    profit=revenue-variable_cost-cfg["fixed"]-marketing-rnd-interest
    g["cash"]+=profit
    g["inventory"]=unsold
    g["brand"]=min(100,max(0,g["brand"]+marketing/650-2.3))
    g["tech"]=min(100,max(0,g["tech"]+rnd/700-1.2))
    g["share"]=min(65,max(1,g["share"]+(sold/max(1,cfg["demand"]*2)-.18)*2.2+(g["brand"]-35)/220))
    # Rival firms adapt and compete for market share.
    for r in g["rivals"]:
        r["price"]*=random.uniform(.96,1.045)
        r["share"]=max(3,min(28,r["share"]+random.uniform(-1.5,1.8)+r["strength"]*.15))
    g["last_profit"]=profit
    g["total_profit"]+=profit
    g["score"]=round(company_value(g)/100+g["share"]*8+g["brand"]*3+g["tech"]*3)
    g["history"].append({"분기":f"{g['round']}분기","매출":round(revenue),"순이익":round(profit),
                         "현금":round(g["cash"]),"시장점유율":round(g["share"],1),
                         "브랜드":round(g["brand"],1),"기술력":round(g["tech"],1)})
    g["logs"].insert(0,f"{g['round']}분기 결산: 매출 {money(revenue)}, 순이익 {money(profit)}, 판매량 {sold:,.0f}개")
    g["news"].insert(0,f"{g['round']}분기 | {g['event']} 속에서 {g['name']} 매출 {money(revenue)} 기록")
    update_missions(g,revenue,profit)
    if g["cash"] < -2500:
        g["game_over"]=True
        g["logs"].insert(0,"현금 흐름 악화로 경영 위기에 빠졌습니다.")
    elif g["round"]>=12:
        g["game_over"]=True
    else:
        g["round"]+=1
        draw_event()

# Landing
if "game" not in st.session_state:
    st.markdown('<div class="hero"><div class="kicker">STRATEGY • ECONOMY • MANAGEMENT</div><div class="hero-title">MARKET TYCOON 2.0</div><div class="hero-sub">경쟁사를 이기고, 위기를 돌파하고, 시장의 정상에 오르세요.</div></div>',unsafe_allow_html=True)
    a,b=st.columns([1.1,.9],gap="large")
    with a:
        st.markdown("### 이번 버전의 핵심")
        st.markdown('<div class="panel"><span class="tag">RIVAL AI</span><span class="tag">EVENT CHOICES</span><span class="tag">UPGRADE TREE</span><span class="tag">ACQUISITION</span><h3>매 분기 달라지는 시장</h3><p class="small">경쟁사의 전략을 분석하고, 돌발 사건에 대응하고, 기술을 개발해 기업을 성장시키세요. 12분기 후 업계 최고의 기업이 되는 것이 목표입니다.</p></div>',unsafe_allow_html=True)
        st.write("• 가격과 생산 전략  • 경쟁사 시장 점유율")
        st.write("• 사건 대응 선택  • 연구개발 업그레이드")
        st.write("• 기업 인수  • 미션과 보상  • 경영 분석")
    with b:
        st.markdown("### 기업 설립")
        company=st.text_input("기업 이름","NOVA CORP",max_chars=24)
        industry=st.selectbox("주력 산업",list(INDUSTRIES.keys()),format_func=lambda x:f"{x} — {INDUSTRIES[x]['desc']}")
        difficulty=st.select_slider("게임 난이도",options=["쉬움","보통","어려움"],value="보통")
        seed=st.number_input("시드 번호",min_value=1,max_value=9999,value=2089,step=1)
        if st.button("🚀 기업 설립하고 시작하기",use_container_width=True):
            init_game(company,industry,difficulty,int(seed))
            st.rerun()
    st.stop()

g=st.session_state.game
cfg=INDUSTRIES[g["industry"]]

with st.sidebar:
    st.markdown("## 📈 MARKET TYCOON")
    st.caption("CEO COMMAND CENTER")
    st.markdown(f"**{g['name']}**")
    st.caption(f"{g['industry']} · {g['difficulty']} 난이도")
    st.progress(min(1,g["round"]/12),text=f"경영 진행도 · {min(g['round'],12)}/12 분기")
    st.metric("기업 가치",money(company_value(g)))
    st.metric("부채",money(g["debt"]))
    st.metric("시장 점유율",f"{g['share']:.1f}%")
    st.metric("보유 현금",money(g["cash"]))
    if st.button("↻ 새 게임 시작",use_container_width=True):
        del st.session_state.game
        st.rerun()
    st.caption("MARKET TYCOON · Student Edition")

st.markdown(f'<div class="hero"><div class="kicker">CEO COMMAND CENTER · {g["industry"].upper()}</div><div class="hero-title">{g["name"]}</div><div class="hero-sub">ROUND {min(g["round"],12):02d} / 12 · 경쟁사를 넘어 시장의 정상을 차지하세요.</div></div>',unsafe_allow_html=True)
metrics=[("보유 현금",money(g["cash"])),("누적 순이익",money(g["total_profit"])),("브랜드 가치",f'{g["brand"]:.1f}/100'),("기술 경쟁력",f'{g["tech"]:.1f}/100')]
cols=st.columns(4)
for c,(label,value) in zip(cols,metrics):
    c.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>',unsafe_allow_html=True)

left,right=st.columns([1.2,.8])
with left:
    st.markdown(f'<div class="event"><b>⚡ 시장 브리핑 · {g["event"]}</b><br><span class="small">{g["event_text"]}</span></div>',unsafe_allow_html=True)
with right:
    st.markdown(f'<div class="panel"><b>📍 현재 시장 점유율</b><h2>{g["share"]:.1f}%</h2><span class="small">브랜드 {g["brand"]:.0f} · 기술력 {g["tech"]:.0f}</span></div>',unsafe_allow_html=True)

if g["pending_event"] and not g["game_over"]:
    ev=g["pending_event"]
    st.markdown("### 🧭 경영진 긴급 제안")
    st.info(ev["desc"])
    options=ev["choices"]
    ec=st.columns(len(options))
    for i,(col,opt) in enumerate(zip(ec,options)):
        with col:
            st.markdown(f'<div class="panel"><b>{opt["title"]}</b><p class="small">{opt["desc"]}</p><b>비용 {money(opt["cost"])}</b></div>',unsafe_allow_html=True)
            if st.button(f"{opt['title']} 선택",key=f"event_{g['round']}_{i}",use_container_width=True):
                if g["cash"]<opt["cost"]:
                    st.warning("현금이 부족해 선택할 수 없습니다.")
                else:
                    g["cash"]-=opt["cost"]
                    g["brand"]=min(100,g["brand"]+opt.get("brand",0))
                    g["tech"]=min(100,g["tech"]+opt.get("tech",0))
                    g["event_demand"]*=opt.get("demand",1)
                    g["event_cost"]*=opt.get("cost_factor",1)
                    g["logs"].insert(0,f"긴급 제안 선택: {opt['title']}")
                    g["pending_event"]=None
                    st.rerun()

if g["game_over"]:
    st.markdown("---")
    st.markdown("## 🏁 경영 시뮬레이션 종료")
    if g["cash"] < -2500: st.error("현금 흐름이 악화되어 기업이 경영 위기에 빠졌습니다.")
    else: st.success("12분기 경영을 완료했습니다. 최종 성과를 확인하세요!")
    st.markdown(f"### 최종 기업 가치: {money(company_value(g))}")
    st.markdown(f"**최종 점수: {g['score']:,}점** · 시장 점유율 {g['share']:.1f}%")
    if g["history"]: st.dataframe(pd.DataFrame(g["history"]),use_container_width=True,hide_index=True)
    st.info("새 게임을 시작해 다른 산업과 전략을 시험해 보세요.")
    st.stop()

tab1,tab2,tab3,tab4=st.tabs(["🎛️ 경영 전략","🏢 시장 경쟁","🧪 연구개발","🎯 미션·뉴스"])
with tab1:
    st.markdown("### 이번 분기 경영 전략")
    st.caption("가격과 생산량을 조절하고, 마케팅과 연구개발에 투자하세요.")
    with st.form("strategy_form"):
        a,b,c=st.columns(3)
        with a:
            price=st.slider("판매 가격 (천 원)",20,260,int(g["price"]),5)
            production=st.slider("생산량 (천 개)",20,260,int(g["production"]),5)
        with b:
            marketing=st.slider("마케팅 예산 (백만 원)",0,3000,int(g["marketing"]),50)
            rnd=st.slider("연구개발 예산 (백만 원)",0,2500,int(g["rnd"]),50)
        with c:
            loan=st.selectbox("신규 대출",[0,500,1000,2000,3000],format_func=lambda x:"없음" if x==0 else money(x))
            st.markdown('<div class="panel"><b>전략 팁</b><p class="small">경쟁사보다 가격을 지나치게 높이면 수요를 잃을 수 있습니다. 생산량은 예상 수요에 맞춰 조절하세요.</p></div>',unsafe_allow_html=True)
        submitted=st.form_submit_button("⚡ 전략 실행 · 분기 결산",use_container_width=True)
        if submitted:
            estimated=marketing+rnd+cfg["fixed"]+production*cfg["cost"]*.65
            if g["cash"]+loan<estimated:
                st.warning("현재 자금으로는 비용 부담이 큽니다. 예산이나 생산량을 조정하세요.")
            else:
                run_turn(price,production,marketing,rnd,loan)
                st.rerun()
with tab2:
    st.markdown("### 🏢 경쟁 기업 현황")
    st.caption("경쟁사도 매 분기 가격과 시장 점유율을 바꿉니다.")
    rival_df=pd.DataFrame([{"기업":r["name"],"시장 점유율":round(r["share"],1),"판매 가격":round(r["price"],1),"기업 규모":r["value"]} for r in g["rivals"]]+[{"기업":g["name"],"시장 점유율":round(g["share"],1),"판매 가격":round(g["price"],1),"기업 규모":round(company_value(g))}])
    st.dataframe(rival_df,use_container_width=True,hide_index=True)
    st.markdown("#### 경쟁사 인수")
    target=st.selectbox("인수할 기업",range(len(g["rivals"])),format_func=lambda i:f'{g["rivals"][i]["name"]} · 예상 인수가 {money(g["rivals"][i]["value"]*1.35)}')
    rival=g["rivals"][target]
    acquisition_cost=rival["value"]*1.35
    st.write(f"인수 비용: **{money(acquisition_cost)}**")
    st.caption("인수하면 경쟁사의 시장 점유율 일부를 흡수하고 기업 규모가 커집니다.")
    if st.button("🤝 기업 인수 협상",use_container_width=True):
        if g["cash"]<acquisition_cost:
            st.error("인수 자금이 부족합니다. 현금을 더 모아야 합니다.")
        else:
            g["cash"]-=acquisition_cost
            g["share"]=min(65,g["share"]+rival["share"]*.65)
            g["brand"]=min(100,g["brand"]+3)
            g["acquisitions"]+=1
            g["logs"].insert(0,f'{rival["name"]} 인수 성공!')
            g["rivals"].pop(target)
            st.success("인수 성공! 시장 점유율이 상승했습니다.")
            st.rerun()
with tab3:
    st.markdown("### 🧪 연구개발 센터")
    st.write(f'현재 기술력: **{g["tech"]:.1f}/100**')
    st.progress(g["tech"]/100)
    for name,up in UPGRADES.items():
        col1,col2=st.columns([3,1])
        with col1:
            st.markdown(f"**{name}**")
            st.caption(f'{up["desc"]} · 기술력 +{up["tech"]}')
        with col2:
            if name in g["upgrades"]:
                st.success("개발 완료")
            elif st.button(f'개발 {money(up["cost"])}',key=f"upgrade_{name}",use_container_width=True):
                if g["cash"]<up["cost"]:
                    st.error("현금이 부족합니다.")
                elif g["tech"]<up["tech"]:
                    st.warning(f'기술력이 {up["tech"]} 이상 필요합니다. 현재 {g["tech"]:.1f}')
                else:
                    g["cash"]-=up["cost"]
                    g["upgrades"].append(name)
                    if name=="차세대 제품 개발": g["brand"]=min(100,g["brand"]+8)
                    if name=="친환경 공정": g["brand"]=min(100,g["brand"]+5)
                    g["logs"].insert(0,f"{name} 개발 완료")
                    st.rerun()
        st.divider()
    if g["upgrades"]:
        st.markdown("**완료한 업그레이드:** "+", ".join(g["upgrades"]))
with tab4:
    st.markdown("### 🎯 기업 성장 미션")
    mission_list=["첫 흑자 달성","브랜드 파워 50 달성","시장 점유율 15% 돌파","기술력 45 달성","분기 매출 10,000M 달성"]
    for m in mission_list:
        if m in g["mission_done"]: st.success(f"✓ {m}")
        else: st.write(f"○ {m}")
    st.metric("미션 보상 누적",money(g["mission_reward"]))
    st.markdown("### 🗞️ 시장 뉴스")
    for item in g["news"][:8]: st.write("• "+item)
    if not g["news"]: st.caption("첫 분기 결산 후 시장 뉴스가 표시됩니다.")

st.markdown("---")
st.markdown("## 📊 경영 분석실")
if g["history"]:
    df=pd.DataFrame(g["history"])
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### 매출 및 순이익 추이")
        melted=df.melt("분기",["매출","순이익"],var_name="항목",value_name="금액")
        chart=alt.Chart(melted).mark_line(point=True,strokeWidth=3).encode(
            x=alt.X("분기:N",sort=None,title=None),y=alt.Y("금액:Q",title="금액 (백만 원)"),
            color=alt.Color("항목:N",scale=alt.Scale(domain=["매출","순이익"],range=["#48c6ef","#f4a261"])),
            tooltip=["분기","항목","금액"]).properties(height=260).configure_view(strokeOpacity=0).configure_axis(labelColor="#fff",titleColor="#fff",gridColor="#29415c")
        st.altair_chart(chart,use_container_width=True)
    with c2:
        st.markdown("#### 시장 경쟁력 변화")
        long=df.melt("분기",["시장점유율","브랜드","기술력"],var_name="지표",value_name="수치")
        chart2=alt.Chart(long).mark_line(point=True,strokeWidth=2.5).encode(
            x=alt.X("분기:N",sort=None,title=None),y=alt.Y("수치:Q",title="지표 (점수 / %)"),
            color=alt.Color("지표:N"),tooltip=["분기","지표","수치"]).properties(height=260).configure_view(strokeOpacity=0).configure_axis(labelColor="#fff",titleColor="#fff",gridColor="#29415c")
        st.altair_chart(chart2,use_container_width=True)
    st.dataframe(df,use_container_width=True,hide_index=True)
else:
    st.info("첫 분기 결산을 진행하면 경영 분석 그래프가 나타납니다.")

with st.expander("📚 게임에 적용된 경제 개념"):
    st.markdown("""
    - **수요와 공급:** 가격, 브랜드, 기술, 경쟁 상황에 따라 판매량이 달라집니다.
    - **고정비용:** 생산량과 관계없이 발생하는 임대료·관리비 등의 비용입니다.
    - **변동비용:** 생산량에 따라 달라지는 원재료·제조 비용입니다.
    - **순이익:** 매출에서 생산비, 고정비, 마케팅비, 연구개발비, 이자 등을 뺀 값입니다.
    - **기회비용:** 한정된 예산을 한 분야에 투자하면 다른 분야에 쓸 자원이 줄어듭니다.
    - **시장 경쟁:** 경쟁 기업의 가격과 점유율 변화가 우리 기업의 수요에 영향을 줍니다.
    """)
with st.expander("📋 CEO 활동 기록"):
    for item in g["logs"][:15]: st.write("• "+item)

st.markdown("---")
st.caption("MARKET TYCOON 2.0 · 학습용 가상 경제 전략 게임이며 실제 투자·사업 결과를 예측하지 않습니다.")
