const API_BASE = 'http://localhost:8000';

const QUESTIONS = [
  {
    id: 'risk_loss',
    text: '투자 원금의 20%를 잃을 가능성이 있다면?',
    options: [
      { value: 1, label: '절대 안 된다' },
      { value: 2, label: '불편하지만 감수' },
      { value: 3, label: '어느 정도 감수' },
      { value: 4, label: '괜찮다' },
      { value: 5, label: '적극 수용' },
    ],
  },
  {
    id: 'time_horizon',
    text: '이번 투자를 얼마나 오래 보유할 계획인가요?',
    options: [
      { value: 1, label: '6개월 미만' },
      { value: 2, label: '6개월 ~ 1년' },
      { value: 3, label: '1 ~ 3년' },
      { value: 4, label: '3 ~ 5년' },
      { value: 5, label: '5년 이상' },
    ],
  },
  {
    id: 'market_crash',
    text: '보유 종목이 하루에 15% 급락하면?',
    options: [
      { value: 1, label: '즉시 전량 매도' },
      { value: 2, label: '절반 매도' },
      { value: 3, label: '보유 유지' },
      { value: 4, label: '소량 추가 매수' },
      { value: 5, label: '적극 추가 매수' },
    ],
  },
  {
    id: 'return_expectation',
    text: '기대하는 연평균 수익률은?',
    options: [
      { value: 1, label: '5% 미만' },
      { value: 2, label: '5 ~ 10%' },
      { value: 3, label: '10 ~ 20%' },
      { value: 4, label: '20 ~ 30%' },
      { value: 5, label: '30% 이상' },
    ],
  },
  {
    id: 'investment_style',
    text: '선호하는 투자 스타일은?',
    options: [
      { value: 1, label: '배당·안정형' },
      { value: 2, label: '가치투자' },
      { value: 3, label: '중립' },
      { value: 4, label: '성장투자' },
      { value: 5, label: '고위험 성장' },
    ],
  },
  {
    id: 'experience',
    text: '주식 투자 경험은?',
    options: [
      { value: 1, label: '없음' },
      { value: 2, label: '1년 미만' },
      { value: 3, label: '1 ~ 3년' },
      { value: 4, label: '3 ~ 5년' },
      { value: 5, label: '5년 이상' },
    ],
  },
];

const SECTORS = ['Technology', 'Healthcare', 'Consumer', 'Fintech', 'Communications'];
const SECTOR_KO = {
  Technology: '기술', Healthcare: '헬스케어', Consumer: '소비재',
  Fintech: '핀테크', Communications: '커뮤니케이션',
};

function buildForm() {
  const qContainer = document.getElementById('questions-container');
  QUESTIONS.forEach((q, i) => {
    const block = document.createElement('div');
    block.className = 'question-block';
    const p = document.createElement('p');
    p.textContent = `${i + 1}. ${q.text}`;
    block.appendChild(p);

    const optDiv = document.createElement('div');
    optDiv.className = 'options';
    q.options.forEach(o => {
      const label = document.createElement('label');
      const input = document.createElement('input');
      input.type = 'radio';
      input.name = q.id;
      input.value = o.value;
      label.appendChild(input);
      label.appendChild(document.createTextNode(o.label));
      input.addEventListener('change', () => {
        optDiv.querySelectorAll('label').forEach(l => l.classList.remove('selected'));
        label.classList.add('selected');
      });
      optDiv.appendChild(label);
    });
    block.appendChild(optDiv);
    qContainer.appendChild(block);
  });

  const sContainer = document.getElementById('sectors-container');
  SECTORS.forEach(s => {
    const label = document.createElement('label');
    label.className = 'sector-label';
    const input = document.createElement('input');
    input.type = 'checkbox';
    input.name = 'sector';
    input.value = s;
    label.appendChild(input);
    label.appendChild(document.createTextNode(SECTOR_KO[s]));
    input.addEventListener('change', () => {
      label.classList.toggle('selected', input.checked);
    });
    sContainer.appendChild(label);
  });
}

function setVisible(id, visible) {
  document.getElementById(id).classList.toggle('hidden', !visible);
}

function formatMarketCap(cap) {
  if (!cap) return 'N/A';
  if (cap >= 1e12) return `$${(cap / 1e12).toFixed(1)}T`;
  if (cap >= 1e9) return `$${(cap / 1e9).toFixed(1)}B`;
  return `$${(cap / 1e6).toFixed(1)}M`;
}

function renderResults(data) {
  const profileEl = document.getElementById('profile-summary');
  const scores = data.scores;
  const profileBox = document.createElement('div');
  profileBox.className = 'profile-box';
  profileBox.innerHTML = '';

  const h2 = document.createElement('h2');
  h2.textContent = '내 투자 프로필';
  profileBox.appendChild(h2);

  const p = document.createElement('p');
  p.textContent = data.profile_summary;
  profileBox.appendChild(p);

  const scoresDiv = document.createElement('div');
  scoresDiv.className = 'scores';
  [
    `위험 허용도 ${scores.risk_tolerance}/10`,
    `투자 기간 ${scores.time_horizon}/10`,
    `성장 선호도 ${scores.growth_preference}/10`,
  ].forEach(text => {
    const item = document.createElement('div');
    item.className = 'score-item';
    item.textContent = text;
    scoresDiv.appendChild(item);
  });
  profileBox.appendChild(scoresDiv);
  profileEl.innerHTML = '';
  profileEl.appendChild(profileBox);

  const stocksEl = document.getElementById('stocks-container');
  stocksEl.innerHTML = '';
  data.stocks.forEach((s, i) => {
    const card = document.createElement('div');
    card.className = 'stock-card';

    const changeClass = s.change_percent >= 0 ? 'change-pos' : 'change-neg';
    const changeSign = s.change_percent >= 0 ? '+' : '';

    const header = document.createElement('div');
    header.className = 'stock-header';

    const infoDiv = document.createElement('div');
    const tickerDiv = document.createElement('div');
    tickerDiv.className = 'stock-ticker';
    tickerDiv.textContent = `${i + 1}. ${s.ticker}`;
    const nameDiv = document.createElement('div');
    nameDiv.className = 'stock-name';
    nameDiv.textContent = s.name;
    infoDiv.appendChild(tickerDiv);
    infoDiv.appendChild(nameDiv);

    const priceDiv = document.createElement('div');
    priceDiv.className = 'stock-price';
    priceDiv.textContent = `$${s.current_price.toFixed(2)}`;
    const changeSpan = document.createElement('span');
    changeSpan.className = changeClass;
    changeSpan.textContent = ` ${changeSign}${s.change_percent.toFixed(2)}%`;
    priceDiv.appendChild(changeSpan);

    header.appendChild(infoDiv);
    header.appendChild(priceDiv);
    card.appendChild(header);

    const stats = document.createElement('div');
    stats.className = 'stock-stats';
    [
      ['PER', s.per ? s.per.toFixed(1) : 'N/A'],
      ['베타', s.beta ? s.beta.toFixed(2) : 'N/A'],
      ['시가총액', formatMarketCap(s.market_cap)],
      ['52주 고가', `$${s.week_52_high.toFixed(2)}`],
      ['52주 저가', `$${s.week_52_low.toFixed(2)}`],
    ].forEach(([label, value]) => {
      const stat = document.createElement('div');
      stat.className = 'stat';
      stat.textContent = label;
      const span = document.createElement('span');
      span.textContent = value;
      stat.appendChild(span);
      stats.appendChild(stat);
    });
    card.appendChild(stats);

    const reason = document.createElement('div');
    reason.className = 'stock-reason';
    reason.textContent = s.reason;
    card.appendChild(reason);

    stocksEl.appendChild(card);
  });
}

function showError(msg) {
  const el = document.getElementById('error-msg');
  el.textContent = msg;
  setVisible('error-msg', true);
}

document.getElementById('test-form').addEventListener('submit', async (e) => {
  e.preventDefault();

  const answers = QUESTIONS.map(q => {
    const val = document.querySelector(`input[name="${q.id}"]:checked`);
    return val ? { question_id: q.id, answer_value: parseInt(val.value, 10) } : null;
  }).filter(Boolean);

  if (answers.length < QUESTIONS.length) {
    showError('모든 질문에 답해 주세요.');
    return;
  }

  const sectors = [...document.querySelectorAll('input[name="sector"]:checked')]
    .map(el => el.value);

  if (sectors.length === 0) {
    showError('섹터를 하나 이상 선택해 주세요.');
    return;
  }

  setVisible('test-section', false);
  setVisible('error-msg', false);
  setVisible('loading', true);

  try {
    const res = await fetch(`${API_BASE}/api/recommend`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ answers, sectors }),
    });

    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || '서버 오류');
    }

    const data = await res.json();
    setVisible('loading', false);
    renderResults(data);
    setVisible('result-section', true);
  } catch (err) {
    setVisible('loading', false);
    setVisible('test-section', true);
    showError(err.message);
  }
});

document.getElementById('retry-btn').addEventListener('click', () => {
  setVisible('result-section', false);
  setVisible('test-section', true);
  document.getElementById('test-form').reset();
  document.querySelectorAll('.options label').forEach(l => l.classList.remove('selected'));
  document.querySelectorAll('.sector-label').forEach(l => l.classList.remove('selected'));
  setVisible('error-msg', false);
});

buildForm();
