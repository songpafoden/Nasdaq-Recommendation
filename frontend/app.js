/* =====================================================================
   종목핏 — 나스닥 종목 추천 (Vanilla JS)
   stock_web 디자인 시안(채택안: 라벨형 입력 + 비교 테이블 결과)을
   현 프로젝트 백엔드(POST /api/recommend)에 맞춰 재작성.

   보안 규칙: AI·서버에서 온 동적 문자열(reason, name, profile_summary)은
   절대 innerHTML 금지 — textContent / createTextNode 만 사용.
   (innerHTML 은 아래 ICONS 의 '상수 SVG 마크업'에만 쓰인다 — 사용자 입력 아님)
   ===================================================================== */
const API_BASE = '';

/* ---------- 아이콘 (상수 SVG 마크업 — 동적 데이터 없음) ---------- */
const ICONS = {
  spark:   '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v4M12 17v4M3 12h4M17 12h4"/><path d="M12 8.5l1.4 2.1L15.5 12l-2.1 1.4L12 15.5l-1.4-2.1L8.5 12l2.1-1.4z"/></svg>',
  check:   '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 6"/></svg>',
  alert:   '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 8v5"/><circle cx="12" cy="16.5" r="0.6" fill="currentColor" stroke="none"/><path d="M10.3 3.9 2.7 17.4A1.6 1.6 0 0 0 4.1 19.8h15.8a1.6 1.6 0 0 0 1.4-2.4L13.7 3.9a1.6 1.6 0 0 0-2.8 0z"/></svg>',
  info:    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8.2v.1"/></svg>',
  user:    '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="3.6"/><path d="M5 20c0-3.6 3.1-6 7-6s7 2.4 7 6"/></svg>',
  refresh: '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 12a8.5 8.5 0 0 1 14.5-6M20.5 12A8.5 8.5 0 0 1 6 18"/><path d="M18 3v3.5h-3.5M6 21v-3.5h3.5"/></svg>',
  chevron: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M6 9l6 6 6-6"/></svg>',
  search:  '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="6.5"/><path d="M20 20l-3.6-3.6"/></svg>',
  quote:   '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M9 7H6a2 2 0 0 0-2 2v3a2 2 0 0 0 2 2h2v-2M9 7v7"/><path d="M19 7h-3a2 2 0 0 0-2 2v3a2 2 0 0 0 2 2h2v-2M19 7v7"/></svg>',
};
function icon(name, className) {
  const s = document.createElement('span');
  if (className) s.className = className;
  s.innerHTML = ICONS[name] || ''; // ICONS = 상수만. 사용자 입력 절대 들어오지 않음.
  return s;
}

/* ---------- 6문항 (백엔드 question_id 와 1:1 일치) ---------- */
const QUESTIONS = [
  {
    id: 'risk_loss', tag: '위험 허용도',
    text: '투자 원금의 20%를 잃을 가능성이 있다면?',
    options: ['절대 안 된다', '불편하지만 감수', '어느 정도 감수', '괜찮다', '적극 수용'],
  },
  {
    id: 'time_horizon', tag: '투자 기간',
    text: '이번 투자를 얼마나 오래 보유할 계획인가요?',
    options: ['6개월 미만', '6개월 ~ 1년', '1 ~ 3년', '3 ~ 5년', '5년 이상'],
  },
  {
    id: 'market_crash', tag: '위험 허용도',
    text: '보유 종목이 하루에 15% 급락하면?',
    options: ['즉시 전량 매도', '절반 매도', '보유 유지', '소량 추가 매수', '적극 추가 매수'],
  },
  {
    id: 'return_expectation', tag: '성장 선호도',
    text: '기대하는 연평균 수익률은?',
    options: ['5% 미만', '5 ~ 10%', '10 ~ 20%', '20 ~ 30%', '30% 이상'],
  },
  {
    id: 'investment_style', tag: '성장 선호도',
    text: '선호하는 투자 스타일은?',
    options: ['배당·안정형', '가치투자', '중립', '성장투자', '고위험 성장'],
  },
  {
    id: 'experience', tag: '투자 경험',
    text: '주식 투자 경험은?',
    options: ['없음', '1년 미만', '1 ~ 3년', '3 ~ 5년', '5년 이상'],
  },
  {
    id: 'volatility_comfort', tag: '위험 허용도',
    text: '보유 종목이 매일 5% 이상 오르내려도 심리적으로 괜찮나요?',
    options: ['매우 불편하다', '꽤 불편하다', '어느 정도 감수', '대체로 괜찮다', '전혀 상관없다'],
  },
  {
    id: 'rebalancing', tag: '투자 기간',
    text: '포트폴리오를 얼마나 자주 점검하고 조정하나요?',
    options: ['매일', '매주', '매달', '분기에 한 번', '1년에 한 번 이하'],
  },
  {
    id: 'dividend_preference', tag: '성장 선호도',
    text: '배당수익과 주가 상승 중 어느 쪽을 더 선호하나요?',
    options: ['배당만 중시', '배당 선호', '둘 다 중요', '주가 상승 선호', '주가 상승만 중시'],
  },
  {
    id: 'knowledge', tag: '투자 경험',
    text: 'PER, 베타, 시가총액 등 재무지표를 얼마나 이해하고 있나요?',
    options: ['전혀 모른다', '기본 용어만 안다', '어느 정도 안다', '잘 이해한다', '심층 분석 가능'],
  },
];

/* ---------- 관심 섹터 (백엔드 Sector Literal 과 일치) ---------- */
const SECTORS = [
  { id: 'AI_Semiconductors',   label: 'AI·반도체' },
  { id: 'Cloud_SaaS',          label: '클라우드·SaaS' },
  { id: 'Cybersecurity',       label: '사이버보안' },
  { id: 'Biotech',             label: '바이오테크' },
  { id: 'Medical_Devices',     label: '의료기기·헬스' },
  { id: 'Ecommerce_Consumer',  label: '이커머스·소비' },
  { id: 'Fintech',             label: '핀테크' },
  { id: 'Social_Media',        label: '소셜미디어·광고' },
  { id: 'Media_Entertainment', label: '미디어·엔터' },
  { id: 'EV_Mobility',         label: 'EV·모빌리티' },
];

const DISCLAIMER =
  '본 화면의 종목·수치는 투자 참고용이며 투자 자문이 아닙니다. ' +
  '투자 판단과 그 결과에 대한 책임은 전적으로 투자자 본인에게 있습니다.';

/* ---------- 점수(1~10) → 레벨 라벨 ---------- */
function levelLabel(dim, score) {
  const pct = score * 10;
  const map = {
    risk:    [[0, '안정 지향'], [40, '균형형'], [70, '공격 지향']],
    horizon: [[0, '단기형'],    [40, '중기형'], [70, '장기 지향']],
    growth:  [[0, '가치 선호'], [40, '혼합형'], [70, '성장 선호']],
  };
  const rows = map[dim];
  let out = rows[0][1];
  for (const [thr, lab] of rows) if (pct >= thr) out = lab;
  return out;
}

/* ---------- 포맷 유틸 ---------- */
function fmtMarketCap(cap) {
  if (cap == null) return '—';
  if (cap >= 1e12) return `$${(cap / 1e12).toFixed(1)}T`;
  if (cap >= 1e9) return `$${(cap / 1e9).toFixed(1)}B`;
  return `$${(cap / 1e6).toFixed(1)}M`;
}
const fmtPer = (v) => (v == null ? '—' : v.toFixed(1));
const fmtBeta = (v) => (v == null ? '—' : v.toFixed(2));
const fmtRange = (lo, hi) =>
  lo == null || hi == null ? '—' : `$${lo.toFixed(2)}–$${hi.toFixed(2)}`;

/* ---------- 앱 상태 ---------- */
const state = {
  view: 'input',          // input | loading | result
  answers: {},            // { question_id: 1~5 }
  sectors: [],            // [Sector]
  error: '',              // 입력 화면 인라인 오류 메시지
  data: null,             // 추천 응답
};

const screenEl = document.getElementById('screen');
const actionEl = document.getElementById('actionbar');

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text; // 항상 textContent — XSS 안전
  return node;
}

/* ===================== 입력 화면 ===================== */
function renderInput() {
  screenEl.innerHTML = '';

  // 인트로
  const intro = el('div', 'intro');
  intro.appendChild(el('div', 'eyebrow', '성향 기반 나스닥 추천'));
  const lead = el('div', 'h-lead');
  lead.appendChild(document.createTextNode('10문항으로 나에게 맞는'));
  lead.appendChild(document.createElement('br'));
  lead.appendChild(document.createTextNode('두 전략으로 나스닥 종목을 추천해요'));
  intro.appendChild(lead);
  intro.appendChild(el('p', null,
    '투자 성향을 진단하고 관심 섹터를 고르면, 재무지표를 참고해 종목을 추천 이유와 함께 알려드려요.'));
  screenEl.appendChild(intro);

  // 오류 박스
  if (state.error) {
    const box = el('div', 'error-box');
    box.setAttribute('role', 'alert');
    box.appendChild(icon('alert', 'ico'));
    const body = el('div');
    body.appendChild(el('p', 'etitle', '추천을 불러오지 못했어요'));
    body.appendChild(el('p', 'etext', state.error));
    box.appendChild(body);
    screenEl.appendChild(box);
  }

  // 성향 테스트
  const answered = Object.keys(state.answers).length;
  const head1 = el('div', 'section-head');
  head1.appendChild(el('span', 'label', '투자 성향 테스트'));
  head1.appendChild(el('span', 'count', `${answered} / ${QUESTIONS.length}`));
  screenEl.appendChild(head1);

  const qList = el('div', 'q-list');
  QUESTIONS.forEach((q, i) => {
    const val = state.answers[q.id];
    const card = el('div', 'q-card' + (val ? ' answered' : ''));

    const top = el('div', 'q-top');
    const num = el('span', 'q-num');
    if (val) num.appendChild(icon('check'));
    else num.textContent = String(i + 1);
    top.appendChild(num);
    const meta = el('div');
    meta.appendChild(el('div', 'q-text', q.text));
    meta.appendChild(el('span', 'q-tag', q.tag));
    top.appendChild(meta);
    card.appendChild(top);

    const opts = el('div', 'q-opts');
    q.options.forEach((label, idx) => {
      const v = idx + 1;
      const btn = el('button', 'q-opt' + (val === v ? ' on' : ''));
      btn.type = 'button';
      const dot = el('span', 'opt-dot');
      dot.appendChild(el('span', 'opt-num', String(v)));
      btn.appendChild(dot);
      btn.appendChild(el('span', 'opt-label', label));
      btn.addEventListener('click', () => {
        state.answers[q.id] = v;
        state.error = '';
        renderInput();
        renderActionbar();
      });
      opts.appendChild(btn);
    });
    card.appendChild(opts);
    qList.appendChild(card);
  });
  screenEl.appendChild(qList);

  // 관심 섹터
  const head2 = el('div', 'section-head');
  head2.appendChild(el('span', 'label', '관심 섹터'));
  head2.appendChild(el('span', 'count', '복수 선택'));
  screenEl.appendChild(head2);

  const tags = el('div', 'sectors');
  SECTORS.forEach((s) => {
    const on = state.sectors.includes(s.id);
    const btn = el('button', 'tag' + (on ? ' on' : ''));
    btn.type = 'button';
    const tick = icon('check', 'tick');
    tick.style.opacity = on ? '1' : '0';
    btn.appendChild(tick);
    btn.appendChild(document.createTextNode(s.label));
    btn.addEventListener('click', () => {
      state.sectors = on ? state.sectors.filter((x) => x !== s.id) : [...state.sectors, s.id];
      renderInput();
      renderActionbar();
    });
    tags.appendChild(btn);
  });
  screenEl.appendChild(tags);
  screenEl.appendChild(el('div')).style.height = '16px';
}

/* ===================== 로딩 화면 ===================== */
let loadingTimer = null;
function renderLoading() {
  screenEl.innerHTML = '';
  const wrap = el('div', 'loading');
  wrap.appendChild(el('div', 'spinner'));
  const title = el('div');
  title.appendChild(el('div', 'l-title', '성향을 분석하고 종목을 추천하는 중…'));
  wrap.appendChild(title);

  const steps = [
    '응답 10문항으로 성향 점수 산출',
    '관심 섹터 내 종목 재무지표 조회',
    '보수·공격 전략 각 5개씩 선별 중',
  ];
  const stepsEl = el('div', 'l-steps');
  const stepNodes = steps.map((s) => {
    const row = el('div', 'l-step');
    const ic = icon('search', 's-ico');
    row.appendChild(ic);
    row.appendChild(document.createTextNode(s));
    row._ico = ic;
    stepsEl.appendChild(row);
    return row;
  });
  wrap.appendChild(stepsEl);
  wrap.appendChild(el('div', 'l-sub', '잠시만 기다려 주세요. 보통 몇 초 정도 걸려요.'));
  screenEl.appendChild(wrap);

  let active = 0;
  const paint = () => {
    stepNodes.forEach((row, i) => {
      row.className = 'l-step ' + (i < active ? 'done' : i === active ? 'active' : '');
      row._ico.innerHTML = ICONS[i < active ? 'check' : 'search'];
    });
  };
  paint();
  clearInterval(loadingTimer);
  loadingTimer = setInterval(() => {
    active = Math.min(active + 1, steps.length - 1);
    paint();
  }, 1100);
}

/* ===================== 결과 화면 ===================== */
function renderResult() {
  clearInterval(loadingTimer);
  screenEl.innerHTML = '';
  const d = state.data;

  const pad = el('div', 'result-pad');

  // 프로필 카드
  const pc = el('div', 'profile-card fade-up');
  const eyebrow = el('div', 'pc-eyebrow');
  eyebrow.appendChild(icon('user', 'e-ico'));
  eyebrow.appendChild(el('span', 'eyebrow', '내 투자 프로필'));
  pc.appendChild(eyebrow);
  pc.appendChild(el('p', 'profile-summary', d.profile_summary)); // textContent

  const badges = el('div', 'badges');
  const sc = d.scores || {};
  [
    { dim: 'risk',    name: '위험 허용도', score: sc.risk_tolerance },
    { dim: 'horizon', name: '투자 기간',   score: sc.time_horizon },
    { dim: 'growth',  name: '성장 선호도', score: sc.growth_preference },
  ].forEach((b) => {
    const score = typeof b.score === 'number' ? b.score : 0;
    const pct = Math.max(0, Math.min(100, score * 10));
    const row = el('div', 'badge-row');
    const top = el('div', 'b-top');
    top.appendChild(el('span', 'b-name', b.name));
    const valNode = el('span', 'b-val', `${score.toFixed(1)}/10`);
    valNode.appendChild(el('span', 'lvl', levelLabel(b.dim, score)));
    top.appendChild(valNode);
    row.appendChild(top);
    const gauge = el('div', 'gauge');
    const fill = el('div', 'fill');
    fill.style.width = pct + '%';
    gauge.appendChild(fill);
    row.appendChild(gauge);
    badges.appendChild(row);
  });
  pc.appendChild(badges);
  pad.appendChild(pc);

  // 전략 탭
  const TABS = [
    { id: 'conservative', label: '🛡 보수 전략', stocks: d.conservative },
    { id: 'aggressive',   label: '🚀 공격 전략', stocks: d.aggressive },
  ];
  let activeTab = 'conservative';

  const tabBar = el('div', 'strat-tabs');
  const tableWrap = el('div', 'strat-table-wrap');

  function buildStockRow(s, i, rows) {
    const up = s.change_percent >= 0;
    const sign = up ? '+' : '';
    const row = el('div', 'cmp-row' + (i === 0 ? ' open' : ''));

    const main = el('button', 'cmp-main');
    main.type = 'button';
    main.appendChild(el('span', 'sc-rank', String(i + 1)));
    const id = el('span', 'cmp-id');
    id.appendChild(el('div', 'sc-ticker', s.ticker));
    id.appendChild(el('div', 'sc-name', s.name));
    main.appendChild(id);
    const right = el('span', 'cmp-right');
    right.appendChild(el('span', 'px', `$${s.current_price.toFixed(2)}`));
    right.appendChild(el('span', 'chg ' + (up ? 'up' : 'down'),
      `${sign}${s.change_percent.toFixed(2)}%`));
    right.appendChild(icon('chevron', 'cmp-chev'));
    main.appendChild(right);
    row.appendChild(main);

    const detail = el('div', 'cmp-detail');
    const inner = el('div', 'cmp-detail-inner');
    const metrics = el('div', 'cmp-metrics');
    [
      ['PER', fmtPer(s.per)],
      ['베타', fmtBeta(s.beta)],
      ['시총', fmtMarketCap(s.market_cap)],
      ['52주', fmtRange(s.week_52_low, s.week_52_high)],
    ].forEach(([k, v]) => {
      const cell = el('div');
      cell.appendChild(el('div', 'm-k', k));
      cell.appendChild(el('div', 'm-v' + (v === '—' ? ' empty' : ''), v));
      metrics.appendChild(cell);
    });
    inner.appendChild(metrics);
    inner.appendChild(el('div', 'cmp-reason', s.reason));
    detail.appendChild(inner);
    row.appendChild(detail);

    main.addEventListener('click', () => {
      const isOpen = row.classList.contains('open');
      rows.forEach((r) => r.classList.remove('open'));
      if (!isOpen) row.classList.add('open');
    });

    rows.push(row);
    return row;
  }

  function renderTabContent() {
    tableWrap.innerHTML = '';
    const tab = TABS.find((t) => t.id === activeTab);
    if (!tab || !tab.stocks || !tab.stocks.length) {
      tableWrap.appendChild(el('p', 'no-stocks', '추천 결과가 없습니다.'));
      return;
    }
    const sh = el('div', 'stocks-head');
    sh.appendChild(el('span', 'label', `${tab.stocks.length}개 추천`));
    sh.appendChild(el('span', 'hint', '성향 적합도 순'));
    tableWrap.appendChild(sh);
    const table = el('div', 'cmp-table fade-up');
    const rows = [];
    tab.stocks.forEach((s, i) => table.appendChild(buildStockRow(s, i, rows)));
    tableWrap.appendChild(table);
  }

  TABS.forEach((tab) => {
    const btn = el('button', 'tab-btn' + (tab.id === activeTab ? ' active' : ''));
    btn.type = 'button';
    btn.textContent = tab.label;
    btn.addEventListener('click', () => {
      if (activeTab === tab.id) return;
      activeTab = tab.id;
      tabBar.querySelectorAll('.tab-btn').forEach((b) => b.classList.remove('active'));
      btn.classList.add('active');
      renderTabContent();
    });
    tabBar.appendChild(btn);
  });

  pad.appendChild(tabBar);
  pad.appendChild(tableWrap);
  renderTabContent();

  // 면책
  const disc = el('div', 'disclaimer');
  disc.appendChild(icon('info', 'd-ico'));
  disc.appendChild(el('p', null, DISCLAIMER));
  pad.appendChild(disc);

  screenEl.appendChild(pad);
  screenEl.scrollTop = 0;
}

/* ===================== 액션바 ===================== */
function renderActionbar() {
  actionEl.innerHTML = '';
  if (state.view === 'input') {
    const answeredAll = QUESTIONS.every((q) => state.answers[q.id]);
    const canSubmit = answeredAll && state.sectors.length > 0;
    const btn = el('button', 'btn');
    btn.type = 'button';
    btn.disabled = !canSubmit;
    btn.textContent = canSubmit
      ? '추천 받기'
      : `추천 받기 · ${Object.keys(state.answers).length}/${QUESTIONS.length} 문항`;
    btn.addEventListener('click', submit);
    actionEl.appendChild(btn);
    actionEl.style.display = '';
  } else if (state.view === 'result') {
    const btn = el('button', 'btn');
    btn.type = 'button';
    btn.appendChild(icon('refresh'));
    btn.appendChild(document.createTextNode(' 다시 테스트하기'));
    btn.addEventListener('click', restart);
    actionEl.appendChild(btn);
    actionEl.style.display = '';
  } else {
    actionEl.style.display = 'none'; // 로딩 중에는 숨김
  }
}

/* ===================== 흐름 제어 ===================== */
async function submit() {
  const answeredAll = QUESTIONS.every((q) => state.answers[q.id]);
  if (!answeredAll || state.sectors.length === 0) return;

  state.view = 'loading';
  state.error = '';
  renderLoading();
  renderActionbar();

  const payload = {
    answers: QUESTIONS.map((q) => ({ question_id: q.id, answer_value: state.answers[q.id] })),
    sectors: state.sectors,
  };

  try {
    const res = await fetch(`${API_BASE}/api/recommend`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      let detail = '일시적인 분석 오류예요. 입력값은 그대로 남겨두었으니 잠시 후 다시 시도해 주세요.';
      if (res.status === 429) detail = '요청이 너무 많아요. 1분 뒤에 다시 시도해 주세요.';
      try {
        const err = await res.json();
        if (err && typeof err.detail === 'string') detail = err.detail;
      } catch (_) { /* JSON 아님 — 기본 메시지 유지 */ }
      throw new Error(detail);
    }
    const data = await res.json();
    if (!data || (!data.conservative?.length && !data.aggressive?.length)) {
      throw new Error('추천 결과가 비어 있어요. 잠시 후 다시 시도해 주세요.');
    }
    state.data = data;
    state.view = 'result';
    renderResult();
    renderActionbar();
  } catch (err) {
    clearInterval(loadingTimer);
    state.error = err.message || '네트워크 오류가 발생했어요. 잠시 후 다시 시도해 주세요.';
    state.view = 'input';
    renderInput();
    renderActionbar();
  }
}

function restart() {
  state.answers = {};
  state.sectors = [];
  state.error = '';
  state.data = null;
  state.view = 'input';
  renderInput();
  renderActionbar();
  screenEl.scrollTop = 0;
}

/* ---------- 초기 렌더 ---------- */
renderInput();
renderActionbar();
