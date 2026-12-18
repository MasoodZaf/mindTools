/* ══════════════════════════════════════════════
   CALCHIVE APPLICATION LOGIC (v2 — SEO/AEO MPA)
══════════════════════════════════════════════ */
const CALCS = [
  {id:'emi',cat:'finance',title:'EMI Calculator',desc:'Monthly loan EMI, total interest paid, and principal-interest split.',tags:['loan','interest'],hot:true},
  {id:'salary',region:'India',cat:'finance',title:'Salary Calculator',desc:'Monthly take-home pay after FY 2026-27 income tax and EPF deductions.',tags:['take-home','tax'],hot:true},
  {id:'tax',region:'India',cat:'finance',title:'Income Tax Calculator',desc:'Compare Old vs New Tax Regime for FY 2026-27 (up to ₹12L zero-tax rebate).',tags:['income tax','regime'],hot:true},
  {id:'pakistan-salary',region:'Pakistan',cat:'finance',title:'Pakistan Salary Calculator',desc:'Monthly take-home pay in Pakistan after 2026-27 income tax and EOBI.',tags:['take-home','salary tax'],isNew:true},
  {id:'pakistan-income-tax',region:'Pakistan',cat:'finance',title:'Pakistan Income Tax Calculator',desc:'Income tax for 2026-27 on salary or business income, from the FBR slabs.',tags:['tax slabs','business tax'],isNew:true},
  {id:'sip',cat:'finance',title:'SIP Calculator',desc:'Monthly mutual fund SIP corpus with invested vs wealth-gain breakdown.',tags:['mutual fund','returns']},
  {id:'compound',cat:'finance',title:'Compound Interest Calculator',desc:'See how principal grows across monthly, quarterly, or annual compounding.',tags:['savings','growth']},
  {id:'mortgage',cat:'finance',title:'Mortgage / Home Loan Calculator',desc:'Home loan monthly payment with down payment and total interest share.',tags:['home loan','property']},
  {id:'roi',cat:'finance',title:'ROI Calculator',desc:'Total return on investment and annualized CAGR for any asset or project.',tags:['return','cagr']},
  {id:'debt',cat:'finance',title:'Debt Payoff Planner',desc:'Compare Debt Avalanche vs Snowball strategies to get debt-free faster.',tags:['avalanche','snowball']},
  {id:'networth',cat:'finance',title:'Net Worth Tracker',desc:'Total assets minus liabilities — saved privately in your browser.',tags:['assets','wealth']},
  {id:'bmi',cat:'health',title:'BMI Calculator',desc:'Body Mass Index with visual WHO category scale and healthy weight range.',tags:['body mass','weight'],hot:true},
  {id:'calorie',cat:'health',title:'Calorie / TDEE Calculator',desc:'Daily maintenance, fat-loss, and muscle-gain calories (Mifflin-St Jeor).',tags:['TDEE','BMR']},
  {id:'pregnancy',cat:'health',title:'Pregnancy Due Date Calculator',desc:'Estimated due date, current gestational week, trimester, and milestones.',tags:['due date','trimester'],hot:true},
  {id:'sleep',cat:'health',title:'Sleep Cycle Calculator',desc:'Optimal bedtimes or wake-up times aligned to 90-minute REM sleep cycles.',tags:['cycles','wake up']},
  {id:'ideal',cat:'health',title:'Ideal Weight Calculator',desc:'Healthy weight range across Robinson, Miller, Devine, and Hamwi formulas.',tags:['weight','body']},
  {id:'water',cat:'health',title:'Water Intake Calculator',desc:'Recommended daily hydration in liters and glasses by weight and climate.',tags:['hydration','daily']},
  {id:'macro',cat:'health',title:'Macro Calculator',desc:'Daily protein, carbohydrate, and fat gram targets for cut, maintain, or bulk.',tags:['protein','nutrition']},
  {id:'pace',cat:'health',title:'Running Pace Calculator',desc:'Min/km, min/mi, speed, and finish times for 5K, 10K, half, and full marathons.',tags:['running','marathon']},
  {id:'gpa',cat:'student',title:'GPA Calculator',desc:'Credit-weighted semester GPA on a 4.0 or 10-point university scale.',tags:['grades','credits'],hot:true},
  {id:'cgpa',region:'India',cat:'student',title:'CGPA to Percentage Calculator',desc:'Convert 10-point or 5-point CGPA using CBSE (×9.5) and university scales.',tags:['cgpa','marks']},
  {id:'percent',cat:'student',title:'Percentage Calculator',desc:'Solve X% of Y, what % X is of Y, percentage change, and markup instantly.',tags:['percent','math']},
  {id:'num2words',cat:'student',title:'Number to Words Converter',desc:'Spell out numbers for cheques and legal contracts (International & Lakh/Crore).',tags:['cheque','words']},
  {id:'love',cat:'fun',title:'Love Compatibility Calculator',desc:'Playful name-hash compatibility score and lighthearted match verdict.',tags:['compatibility','names']},
  {id:'lucky',cat:'fun',title:'Life Path & Numerology Calculator',desc:'Pythagorean life path number, destiny name number, and lucky color.',tags:['numerology','life path']},
  {id:'zodiac',cat:'fun',title:'Zodiac & Birth Sign Calculator',desc:'Western Sun sign, approximate Moon sign, Chinese zodiac, and element.',tags:['astrology','zodiac'],isNew:true},
  {id:'wyr',cat:'fun',title:'Couple Compatibility Quiz',desc:'Side-by-side 5-question lifestyle quiz to compare two partners.',tags:['quiz','couple']},
  {id:'age',cat:'utility',title:'Age Calculator',desc:'Exact chronological age in years, months, and days plus next birthday countdown.',tags:['DOB','birthday'],hot:true},
  {id:'date',cat:'utility',title:'Date Duration Calculator',desc:'Exact calendar days, weekdays, and weekends between two dates or +/- days.',tags:['days','deadline']},
  {id:'tip',cat:'utility',title:'Tip & Bill Splitter',desc:'Calculate restaurant tip percentage and split the check evenly per person.',tags:['restaurant','split']},
  {id:'discount',cat:'utility',title:'Discount Calculator',desc:'Final sale price and exact money saved after single discounts.',tags:['sale','savings']},
  {id:'currency',cat:'utility',title:'Currency Converter',desc:'Convert between 30 world currencies with quick major-pair benchmarks.',tags:['forex','exchange'],isNew:true},
  {id:'unit',cat:'utility',title:'Unit Converter',desc:'Instant conversions across weight, length, temperature, volume, speed, and area.',tags:['convert','metric']}
];

const HOT = new Set(['emi','bmi','salary','tax','gpa','age','pregnancy','sip']);
const RELATED = {
  bmi:['calorie','ideal','water','macro'], emi:['mortgage','sip','compound','salary'],
  age:['date','pregnancy','sleep'], calorie:['bmi','macro','water','ideal'],
  gpa:['cgpa','percent'], sip:['compound','roi','emi'], compound:['sip','roi','emi'],
  salary:['tax','emi','sip'], tax:['salary','sip','roi'],
  'pakistan-salary':['pakistan-income-tax','emi','percent'], 'pakistan-income-tax':['pakistan-salary','emi','percent'],
  pregnancy:['date','age','water'], mortgage:['emi','compound','salary'],
  macro:['calorie','bmi','water'], networth:['compound','sip','debt'],
  water:['bmi','calorie','sleep'], roi:['compound','sip','networth'],
  date:['age','pregnancy'], lucky:['zodiac','wyr','love'],
  tip:['discount','percent','currency'], discount:['tip','percent'],
  percent:['gpa','cgpa','discount'], currency:['unit','tip','discount'],
  cgpa:['gpa','percent'], wyr:['love','lucky','zodiac'], zodiac:['lucky','age','wyr'],
  debt:['emi','networth','compound'], unit:['currency','pace'],
  num2words:['percent','emi'], pace:['calorie','bmi','water'], ideal:['bmi','calorie','macro'], sleep:['water','calorie','age']
};

const DAILY_QS = [
  {q:"Invest ₹10,000/month at 12% p.a. for 10 years — approximate corpus?",opts:["₹12.0 lakhs","₹23.2 lakhs","₹35.0 lakhs","₹50.0 lakhs"],ans:1,exp:"A monthly SIP of ₹10,000 at 12% for 10 years compounds to ~₹23.23 lakhs on ₹12L invested."},
  {q:"An item costs $800. Take 25% off, then an extra 10% off. Final price?",opts:["$500","$520","$540","$560"],ans:2,exp:"25% off $800 = $600. Then 10% off $600 = $540 (an effective 32.5% discount, not 35%)."},
  {q:"A Body Mass Index (BMI) of 27.0 falls into which WHO adult category?",opts:["Underweight","Normal weight","Overweight","Obese"],ans:2,exp:"WHO adult BMI 25.0–29.9 is classified as Overweight; 18.5–24.9 is Normal weight."},
  {q:"At 9% annual compound interest, roughly how long until money doubles?",opts:["6 years","8 years","11 years","14 years"],ans:1,exp:"By the Rule of 72: 72 ÷ 9% = 8 years to double your principal."},
  {q:"Which debt strategy mathematically minimizes total interest paid?",opts:["Minimum payments","Debt Avalanche (highest rate first)","Debt Snowball (smallest balance first)","Equal split"],ans:1,exp:"Targeting the highest APR first (Avalanche) always minimizes total interest cost."},
  {q:"Baseline daily water intake for a 70 kg adult in temperate weather?",opts:["1.2 L","1.8 L","2.5 L","4.2 L"],ans:2,exp:"At ~35 ml per kg of body weight, 70 kg × 0.035 L = 2.45 L/day before exercise."},
  {q:"Monthly EMI on a ₹5,00,000 loan at 10% p.a. for 5 years?",opts:["₹8,333","₹9,650","₹10,624","₹12,150"],ans:2,exp:"Exact monthly EMI is ₹10,624 (total repayment ₹6,37,411; total interest ₹1,37,411)."}
];

const SMART_RULES = [
  {title:"Rule of 72",tag:"Compound Math",desc:"Divide 72 by your annual return % to estimate how many years it takes to double your money (e.g., 72 ÷ 12% = 6 years)."},
  {title:"50 / 30 / 20 Budget",tag:"Personal Finance",desc:"Allocate 50% of take-home pay to essentials, 30% to lifestyle wants, and at least 20% to savings or debt payoff."},
  {title:"90-Minute Sleep Rule",tag:"Health & Recovery",desc:"Waking at the end of a 90-minute sleep cycle (6h, 7.5h, or 9h) avoids deep-sleep grogginess."},
  {title:"28 / 36 Mortgage Rule",tag:"Home Buying",desc:"Keep housing EMI under 28% of gross monthly income and total debt EMIs under 36% for safe cash flow."},
  {title:"Mifflin-St Jeor Deficit",tag:"Nutrition",desc:"A sustainable 500 kcal/day deficit below TDEE yields ~0.45 kg (1 lb) of fat loss per week without crash dieting."},
  {title:"4% Safe Withdrawal",tag:"Retirement",desc:"A retirement portfolio equal to 25× your annual expenses historically sustains a 4% inflation-adjusted withdrawal."},
  {title:"Stacked Discount Trap",tag:"Everyday Math",desc:"Successive discounts multiply rather than add: 20% off followed by 20% off equals 36% off (0.8 × 0.8 = 0.64), not 40%."}
];

/* ── STORAGE & CURRENCY ── */
const LS = {
  get:(k,d)=>{try{const v=localStorage.getItem(k);return v===null?d:JSON.parse(v);}catch(e){return d;}},
  set:(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
};

const CURRENCIES = {
  USD:{sym:'$',locale:'en-US',emiP:25000,mortP:400000,mortD:80000,ciP:10000,roiC:10000,roiR:14500,debtEx:200,tipB:85,discP:120,sipA:250},
  INR:{sym:'₹',locale:'en-IN',emiP:500000,mortP:5000000,mortD:1000000,ciP:100000,roiC:100000,roiR:145000,debtEx:3000,tipB:1500,discP:2500,sipA:10000,mult:10},
  EUR:{sym:'€',locale:'en-IE',emiP:25000,mortP:350000,mortD:70000,ciP:10000,roiC:10000,roiR:14500,debtEx:200,tipB:75,discP:120,sipA:200},
  GBP:{sym:'£',locale:'en-GB',emiP:20000,mortP:300000,mortD:60000,ciP:10000,roiC:10000,roiR:14500,debtEx:150,tipB:65,discP:100,sipA:200},
  PKR:{sym:'Rs ',locale:'en-PK',emiP:1000000,mortP:15000000,mortD:4500000,ciP:500000,roiC:500000,roiR:725000,debtEx:10000,tipB:5000,discP:8000,sipA:20000,mult:30},
  AED:{sym:'AED ',locale:'en-AE',emiP:100000,mortP:1500000,mortD:300000,ciP:40000,roiC:40000,roiR:58000,debtEx:750,tipB:250,discP:400,sipA:1000,mult:4},
  SAR:{sym:'SAR ',locale:'en-SA',emiP:100000,mortP:1200000,mortD:240000,ciP:40000,roiC:40000,roiR:58000,debtEx:750,tipB:250,discP:400,sipA:1000,mult:4}
};
/* Every other currency: [symbol, example amounts relative to the USD ones, 'L' lakh grouping | '0' no decimals].
   The scale only sizes the starting example; it is not an exchange rate. */
const MORE_CURRENCIES = {
  AUD:['A$',1.5],CAD:['C$',1.4],NZD:['NZ$',1.7],CHF:['CHF ',1],SEK:['kr ',10],NOK:['kr ',10],DKK:['kr ',7],ISK:['kr ',140,'0'],
  PLN:['zł ',4],CZK:['Kč ',22],HUF:['Ft ',350,'0'],RON:['lei ',4.5],UAH:['₴',40],RUB:['₽',90],TRY:['₺',40],GEL:['₾',2.7],
  AMD:['֏',400,'0'],AZN:['₼',1.7],KZT:['₸',500,'0'],UZS:['UZS ',12500,'0'],KGS:['KGS ',90],TJS:['TJS ',10],AFN:['AFN ',70],BDT:['৳',120,'L'],
  NPR:['NRs ',130,'L'],LKR:['LKR ',300],MVR:['MVR ',15],BTN:['Nu ',85,'L'],QAR:['QAR ',3.6],KWD:['KWD ',0.3],BHD:['BHD ',0.4],OMR:['OMR ',0.4],
  JOD:['JOD ',0.7],IQD:['IQD ',1300,'0'],ILS:['₪',3.6],EGP:['E£',50],MAD:['MAD ',10],TND:['TND ',3],DZD:['DZD ',130],NGN:['₦',1500],
  GHS:['GH₵',12],KES:['KSh ',130],UGX:['USh ',3700,'0'],TZS:['TSh ',2600,'0'],RWF:['RF ',1400,'0'],ETB:['Br ',130],ZAR:['R ',18],BWP:['P ',13.5],
  ZMW:['K ',25],MUR:['MUR ',45],XOF:['CFA ',600,'0'],XAF:['FCFA ',600,'0'],JPY:['¥',150,'0'],CNY:['CN¥',7],HKD:['HK$',7.8],TWD:['NT$',32,'0'],
  KRW:['₩',1400,'0'],SGD:['S$',1.3],MYR:['RM ',4.4],BND:['B$',1.3],IDR:['Rp ',16000,'0'],THB:['฿',34],VND:['₫',25000,'0'],PHP:['₱',57],
  KHR:['៛',4000,'0'],LAK:['₭',21000,'0'],MMK:['K ',2100,'0'],MNT:['₮',3500,'0'],FJD:['FJ$',2.2],PGK:['K ',4],MXN:['MX$',20],BRL:['R$',5.5],
  ARS:['AR$',1400,'0'],CLP:['CL$',950,'0'],COP:['CO$',4000,'0'],PEN:['S/ ',3.7],UYU:['$U ',40],PYG:['₲',7500,'0'],BOB:['Bs ',7],CRC:['₡',500,'0'],
  GTQ:['Q ',7.7],DOP:['RD$',60],JMD:['J$',160],TTD:['TT$',6.8]
};
Object.entries(MORE_CURRENCIES).forEach(([code, [sym, mult, flag]]) => {
  const c = {...CURRENCIES.USD, sym, mult, locale: flag === 'L' ? 'en-IN' : 'en-US', whole: flag === '0'};
  ['emiP','mortP','mortD','ciP','roiC','roiR','debtEx','tipB','discP','sipA'].forEach(k => { c[k] = Math.round(c[k] * mult); });
  CURRENCIES[code] = c;
});
/* Where the device is decides the starting currency (IANA time zones by country). Europe falls back to EUR, anywhere else to USD. */
const CURRENCY_ZONES = {
  PKR:'Asia/Karachi',
  INR:'Asia/Kolkata,Calcutta',
  AED:'Asia/Dubai',
  SAR:'Asia/Riyadh',
  GBP:'Europe/London,Belfast,Jersey,Guernsey,Isle_of_Man',
  EUR:'Asia/Nicosia,Famagusta Africa/Ceuta Atlantic/Canary,Madeira,Azores America/Guadeloupe,Martinique,Cayenne,Miquelon,Marigot,St_Barthelemy Indian/Reunion,Mayotte',
  AUD:'Antarctica/Macquarie Pacific/Nauru,Tarawa,Kanton,Kiritimati,Funafuti',
  CAD:'America/St_Johns,Halifax,Glace_Bay,Moncton,Goose_Bay,Blanc-Sablon,Toronto,Iqaluit,Atikokan,Winnipeg,Resolute,Rankin_Inlet,Regina,Swift_Current,Edmonton,Cambridge_Bay,Inuvik,Vancouver,Creston,Dawson_Creek,Fort_Nelson,Whitehorse,Dawson,Coral_Harbour,Montreal',
  NZD:'Pacific/Auckland,Chatham,Rarotonga,Niue,Fakaofo',
  CHF:'Europe/Zurich,Vaduz',
  SEK:'Europe/Stockholm',
  NOK:'Europe/Oslo Arctic/Longyearbyen',
  DKK:'Europe/Copenhagen America/Nuuk,Danmarkshavn,Scoresbysund,Thule Atlantic/Faroe',
  ISK:'Atlantic/Reykjavik',
  PLN:'Europe/Warsaw',
  CZK:'Europe/Prague',
  HUF:'Europe/Budapest',
  RON:'Europe/Bucharest',
  UAH:'Europe/Simferopol,Kyiv,Kiev',
  RUB:'Europe/Kaliningrad,Moscow,Kirov,Volgograd,Astrakhan,Saratov,Ulyanovsk,Samara Asia/Yekaterinburg,Omsk,Novosibirsk,Barnaul,Tomsk,Novokuznetsk,Krasnoyarsk,Irkutsk,Chita,Yakutsk,Khandyga,Vladivostok,Ust-Nera,Magadan,Sakhalin,Srednekolymsk,Kamchatka,Anadyr',
  TRY:'Europe/Istanbul Asia/Istanbul',
  GEL:'Asia/Tbilisi',
  AMD:'Asia/Yerevan',
  AZN:'Asia/Baku',
  KZT:'Asia/Almaty,Qyzylorda,Qostanay,Aqtobe,Aqtau,Atyrau,Oral',
  UZS:'Asia/Samarkand,Tashkent',
  KGS:'Asia/Bishkek',
  TJS:'Asia/Dushanbe',
  AFN:'Asia/Kabul',
  BDT:'Asia/Dhaka,Dacca',
  NPR:'Asia/Kathmandu,Katmandu',
  LKR:'Asia/Colombo',
  MVR:'Indian/Maldives',
  BTN:'Asia/Thimphu,Thimbu',
  QAR:'Asia/Qatar',
  KWD:'Asia/Kuwait',
  BHD:'Asia/Bahrain',
  OMR:'Asia/Muscat',
  JOD:'Asia/Amman',
  IQD:'Asia/Baghdad',
  ILS:'Asia/Jerusalem,Tel_Aviv',
  EGP:'Africa/Cairo',
  MAD:'Africa/Casablanca,El_Aaiun',
  TND:'Africa/Tunis',
  DZD:'Africa/Algiers',
  NGN:'Africa/Lagos',
  GHS:'Africa/Accra',
  KES:'Africa/Nairobi',
  UGX:'Africa/Kampala',
  TZS:'Africa/Dar_es_Salaam',
  RWF:'Africa/Kigali',
  ETB:'Africa/Addis_Ababa',
  ZAR:'Africa/Johannesburg',
  BWP:'Africa/Gaborone',
  ZMW:'Africa/Lusaka',
  MUR:'Indian/Mauritius',
  XOF:'Africa/Dakar,Abidjan,Bamako,Ouagadougou,Niamey,Lome,Porto-Novo,Bissau',
  XAF:'Africa/Douala,Libreville,Ndjamena,Brazzaville,Bangui,Malabo',
  JPY:'Asia/Tokyo',
  CNY:'Asia/Shanghai,Urumqi,Chongqing,Harbin,Kashgar',
  HKD:'Asia/Hong_Kong',
  TWD:'Asia/Taipei',
  KRW:'Asia/Seoul',
  SGD:'Asia/Singapore',
  MYR:'Asia/Kuala_Lumpur,Kuching',
  BND:'Asia/Brunei',
  IDR:'Asia/Jakarta,Pontianak,Makassar,Jayapura,Ujung_Pandang',
  THB:'Asia/Bangkok',
  VND:'Asia/Ho_Chi_Minh,Saigon',
  PHP:'Asia/Manila',
  KHR:'Asia/Phnom_Penh',
  LAK:'Asia/Vientiane',
  MMK:'Asia/Yangon,Rangoon',
  MNT:'Asia/Ulaanbaatar,Hovd',
  FJD:'Pacific/Fiji',
  PGK:'Pacific/Port_Moresby,Bougainville',
  MXN:'America/Mexico_City,Cancun,Merida,Monterrey,Matamoros,Chihuahua,Ciudad_Juarez,Ojinaga,Mazatlan,Bahia_Banderas,Hermosillo,Tijuana,Ensenada,Santa_Isabel',
  BRL:'America/Noronha,Belem,Fortaleza,Recife,Araguaina,Maceio,Bahia,Sao_Paulo,Campo_Grande,Cuiaba,Santarem,Porto_Velho,Boa_Vista,Manaus,Eirunepe,Rio_Branco',
  ARS:'America/Argentina/Buenos_Aires,Argentina/Cordoba,Argentina/Salta,Argentina/Jujuy,Argentina/Tucuman,Argentina/Catamarca,Argentina/La_Rioja,Argentina/San_Juan,Argentina/Mendoza,Argentina/San_Luis,Argentina/Rio_Gallegos,Argentina/Ushuaia,Buenos_Aires,Catamarca,Cordoba,Jujuy,Mendoza',
  CLP:'America/Santiago,Coyhaique,Punta_Arenas Pacific/Easter',
  COP:'America/Bogota',
  PEN:'America/Lima',
  UYU:'America/Montevideo',
  PYG:'America/Asuncion',
  BOB:'America/La_Paz',
  CRC:'America/Costa_Rica',
  GTQ:'America/Guatemala',
  DOP:'America/Santo_Domingo',
  JMD:'America/Jamaica',
  TTD:'America/Port_of_Spain'
};

/* Values from a shared link. New links carry them after '#', which browsers never send to a
   server; older '?' links still work. The values are then taken out of the address bar, so ad
   and analytics scripts that read the page address can't see someone's salary or weight. */
const SHARED_PARAMS = new URLSearchParams(location.hash.includes('=') ? location.hash.slice(1) : location.search);
if(document.body.dataset.calcId && (location.search || location.hash.includes('='))) history.replaceState(null, '', location.pathname);

function detectDefaultCurrency(){
  const shared = SHARED_PARAMS.get('cur');   /* a shared link keeps its sender's currency */
  if(shared && CURRENCIES[shared]) return shared;
  const saved = LS.get('ch-cur', null);
  if(saved && CURRENCIES[saved]) return saved;
  try {
    const tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
    const cut = tz.indexOf('/'), area = tz.slice(0, cut + 1), city = tz.slice(cut + 1);
    if(area === 'Australia/') return 'AUD';
    for(const code in CURRENCY_ZONES)
      if(CURRENCY_ZONES[code].split(' ').some(g => g.startsWith(area) && g.slice(area.length).split(',').includes(city))) return code;
    if(area === 'Europe/') return 'EUR';
  } catch(e){}
  return 'USD';
}
let activeCur = detectDefaultCurrency();

/* force: true = always Indian rupees, or a currency code such as 'PKR' */
function fmtMoney(val, dec=0, force=false){
  const c = force ? CURRENCIES[force === true ? 'INR' : force] : (CURRENCIES[activeCur] || CURRENCIES.USD);
  const n = Number(val) || 0;
  const sign = n < 0 ? '-' : '';
  if(c.whole) dec = 0;
  return sign + c.sym + Math.abs(n).toLocaleString(c.locale, {minimumFractionDigits:dec, maximumFractionDigits:dec});
}

function setGlobalCurrency(code){
  if(!CURRENCIES[code]) return;
  activeCur = code;
  LS.set('ch-cur', code);
  document.querySelectorAll('.cur-sym').forEach(el => el.textContent = CURRENCIES[code].sym);
  const sel = document.getElementById('global-cur');
  if(sel) sel.value = code;
  const cid = document.body.dataset.calcId;
  if(cid && ['emi','sip','compound','mortgage','roi','debt','networth','tip','discount'].includes(cid)){
    runInitialCalc(cid, false);
  }
}

/* ── THEME ── */
function toggleTheme(){
  const d = document.documentElement.getAttribute('data-theme') === 'dark';
  const t = d ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', t);
  LS.set('ch-theme', t);
  const btn = document.getElementById('theme-btn');
  if(btn) btn.textContent = t === 'dark' ? '☀ Light' : '◑ Dark';
}
function initTheme(){
  const t = LS.get('ch-theme', 'dark');
  document.documentElement.setAttribute('data-theme', t);
  const btn = document.getElementById('theme-btn');
  if(btn) btn.textContent = t === 'dark' ? '☀ Light' : '◑ Dark';
}

/* ── STREAK & PERSONALISATION ── */
function initStreak(){
  const s = LS.get('ch-streak', {count:0,last:''});
  const today = new Date().toDateString();
  if(s.last === today){ showStreak(s.count); return; }
  const yest = new Date(Date.now() - 86400000).toDateString();
  const nc = s.last === yest ? s.count + 1 : 1;
  LS.set('ch-streak', {count:nc, last:today});
  showStreak(nc);
}
function showStreak(n){
  const el = document.getElementById('streak-el');
  if(el) el.textContent = n > 1 ? '🔥 ' + n + ' day streak' : '';
}

function bumpFreq(id){ const f=LS.get('ch-freq',{}); f[id]=(f[id]||0)+1; LS.set('ch-freq',f); }
function getTopFreq(n){ return Object.entries(LS.get('ch-freq',{})).sort((a,b)=>b[1]-a[1]).slice(0,n).map(x=>x[0]); }
function addHistory(id,title){ let h=LS.get('ch-hist',[]); h=h.filter(x=>x.id!==id); h.unshift({id,title}); LS.set('ch-hist',h.slice(0,6)); }
function getPins(){ return LS.get('ch-pins',[]); }
function isPinned(id){ return getPins().includes(id); }

function togglePin(id, e){
  if(e){ e.preventDefault(); e.stopPropagation(); }
  let pins = getPins();
  pins = pins.includes(id) ? pins.filter(x=>x!==id) : [...pins, id].slice(0,8);
  LS.set('ch-pins', pins);
  renderPers();
  if(document.getElementById('calc-grid')) renderGrid(currentCat);
}

function renderPers(){
  const pins = getPins(), freq = getTopFreq(5).filter(id=>!pins.includes(id)), hist = LS.get('ch-hist',[]), f = LS.get('ch-freq',{});
  const ps = document.getElementById('pers-pinned-section'), pstrip = document.getElementById('pinned-strip');
  if(ps && pstrip){
    ps.style.display = pins.length ? '' : 'none';
    pstrip.innerHTML = pins.map(id=>{const c=CALCS.find(x=>x.id===id); return c?`<a class="pin-btn" href="/${id}-calculator">★ ${c.title}</a>`:'';}).join('');
  }
  const fs = document.getElementById('pers-freq-section'), fstrip = document.getElementById('freq-strip');
  if(fs && fstrip){
    const top = freq.filter(id=>f[id]>1).slice(0,4);
    fs.style.display = top.length > 0 ? '' : 'none';
    fstrip.innerHTML = top.map(id=>{const c=CALCS.find(x=>x.id===id); return c?`<a class="freq-btn" href="/${id}-calculator">${c.title}<span class="freq-count">${f[id]}×</span></a>`:'';}).join('');
  }
  const rr = document.getElementById('recent-row');
  if(rr){
    const recent = hist.filter(x=>!pins.includes(x.id)).slice(0,4);
    rr.innerHTML = recent.map(x=>`<a class="recent-chip" href="/${x.id}-calculator">${x.title}</a>`).join('');
  }
}

/* ── HOME GRID & SEARCH ── */
let currentCat = 'all';
let isCompact = false;

function cardHTML(c){
  const pinned = isPinned(c.id);
  const badges = (HOT.has(c.id)?'<span class="cc-badge badge-hot">Popular</span>':'') + (c.isNew?'<span class="cc-badge badge-new">New</span>':'') + (c.region?`<span class="cc-badge badge-new">${c.region}</span>`:'');
  return `<div class="calc-card-wrap">
    <a class="calc-card cat-${c.cat}" href="/${c.id}-calculator">
      <div class="cc-top"><span class="cc-cat">${c.cat}</span>${badges}</div>
      <div class="cc-title">${c.title}</div>
      <div class="cc-desc">${c.desc}</div>
      <div class="cc-tags">${c.tags.map(t=>`<span class="cc-tag">${t}</span>`).join('')}</div>
    </a>
    <button type="button" class="cc-pin${pinned?' on':''}" aria-label="Pin ${c.title}" title="Pin calculator" onclick="togglePin('${c.id}',event)">★</button>
  </div>`;
}

function renderGrid(cat){
  const grid = document.getElementById('calc-grid');
  if(!grid) return;
  currentCat = cat || 'all';
  const list = currentCat === 'all' ? CALCS : CALCS.filter(c=>c.cat===currentCat);
  const pins = getPins(), freq = LS.get('ch-freq',{});
  document.querySelectorAll('.cat-tab').forEach(b => b.classList.toggle('on', b.dataset.cat === currentCat));
  document.querySelectorAll('.nav-btn[data-nav-cat]').forEach(b => b.classList.toggle('on', b.dataset.navCat === currentCat));
  const lbl = document.getElementById('count-label');
  if(lbl) lbl.textContent = (currentCat === 'all' ? 'All calculators ('+list.length+')' : currentCat.charAt(0).toUpperCase()+currentCat.slice(1)+' calculators ('+list.length+')');
  const sorted = [...list].sort((a,b)=>{
    const ap=pins.includes(a.id)?2:0, bp=pins.includes(b.id)?2:0;
    const ah=HOT.has(a.id)?1:0, bh=HOT.has(b.id)?1:0;
    return (bp-ap)||(bh-ah)||((freq[b.id]||0)-(freq[a.id]||0));
  });
  grid.innerHTML = sorted.map(cardHTML).join('');
  grid.classList.toggle('compact', isCompact);
}

function handleSearch(){
  const inp = document.getElementById('searchInput');
  const grid = document.getElementById('calc-grid');
  if(!inp || !grid) return;
  const q = inp.value.toLowerCase().trim();
  if(!q){ renderGrid(currentCat); return; }
  const list = CALCS.filter(c => c.title.toLowerCase().includes(q) || c.desc.toLowerCase().includes(q) || c.tags.some(t=>t.toLowerCase().includes(q)));
  const lbl = document.getElementById('count-label');
  if(lbl) lbl.textContent = list.length + ' matching calculator' + (list.length===1?'':'s');
  grid.innerHTML = list.length ? list.map(cardHTML).join('') : `<div style="grid-column:1/-1;text-align:center;padding:2.5rem;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius);color:var(--ink2)">No calculators matched "<strong>${q.replace(/[<>&"]/g,'')}</strong>". <button type="button" onclick="document.getElementById('searchInput').value='';renderGrid('all')" style="margin-left:8px;color:var(--accent);background:none;border:none;font-weight:700;cursor:pointer;text-decoration:underline">Show all 33 calculators</button></div>`;
}

function switchTab(cat){
  const grid = document.getElementById('calc-grid');
  if(!grid){ window.location.href = '/?cat=' + encodeURIComponent(cat); return; }
  renderGrid(cat);
  const url = cat === 'all' ? '/' : '/?cat=' + cat;
  history.replaceState(null, '', url);
}

function toggleCompact(){
  isCompact = !isCompact;
  LS.set('ch-compact', isCompact);
  const g = document.getElementById('calc-grid');
  if(g) g.classList.toggle('compact', isCompact);
  const btn = document.getElementById('compact-btn');
  if(btn){ btn.textContent = isCompact ? '⊞ Expanded' : '⊞ Compact'; btn.classList.toggle('on', isCompact); }
}

function updateTabCounts(){
  ['finance','health','student','fun','utility'].forEach(cat=>{
    const el = document.getElementById('ct-'+cat);
    if(el) el.textContent = CALCS.filter(c=>c.cat===cat).length;
  });
  const all = document.getElementById('ct-all');
  if(all) all.textContent = CALCS.length;
}

function initDaily(){
  const qEl = document.getElementById('daily-q'), oEl = document.getElementById('daily-opts');
  if(!qEl || !oEl) return;
  const di = Math.floor(Date.now()/86400000) % DAILY_QS.length;
  const c = DAILY_QS[di];
  const saved = LS.get('ch-daily-'+di, null);
  qEl.textContent = c.q;
  if(saved !== null){
    oEl.innerHTML = c.opts.map((o,i)=>`<div style="padding:7px 10px;border-radius:8px;font-size:12px;font-weight:600;border:1px solid ${i===c.ans?'var(--accent2)':i===saved?'var(--accent)':'var(--border)'};background:${i===c.ans?'rgba(45,122,94,.12)':i===saved&&i!==c.ans?'var(--accent-soft)':'var(--bg)'};color:${i===c.ans?'var(--accent2)':i===saved&&i!==c.ans?'var(--accent)':'var(--ink2)'};margin-bottom:4px">${o}${i===c.ans?' ✓':i===saved&&i!==c.ans?' ✗':''}</div>`).join('') + `<div style="font-size:11.5px;color:var(--ink2);background:var(--bg);border-radius:8px;padding:.65rem .8rem;margin-top:.5rem;border:1px solid var(--border);line-height:1.55">${c.exp}</div>`;
  } else {
    oEl.innerHTML = `<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px">${c.opts.map((o,i)=>`<button type="button" onclick="answerDaily(${di},${i})" style="padding:8px 10px;border:1px solid var(--border2);border-radius:8px;background:var(--bg);color:var(--ink2);font-size:12px;font-weight:600;cursor:pointer;text-align:left;font-family:var(--font-sans);line-height:1.4">${o}</button>`).join('')}</div>`;
  }
  const ri = Math.floor(Date.now()/86400000) % SMART_RULES.length;
  const r = SMART_RULES[ri];
  const rtEl = document.getElementById('rule-title');
  if(rtEl){
    rtEl.textContent = r.title;
    document.getElementById('rule-tag').textContent = r.tag;
    document.getElementById('rule-desc').textContent = r.desc;
  }
}
function answerDaily(di, chosen){ LS.set('ch-daily-'+di, chosen); initDaily(); }

/* ── HELPERS: TOAST, ERRORS, DEEP LINKS, LOCAL DATE PARSING ── */
function toast(msg){
  let t = document.getElementById('ch-toast');
  if(!t){
    t = document.createElement('div');
    t.id = 'ch-toast';
    t.setAttribute('role', 'status');
    t.style.cssText = 'position:fixed;bottom:1.75rem;left:50%;transform:translateX(-50%);background:var(--footer-bg);color:var(--footer-fg);font-family:var(--font-mono);font-size:12px;padding:.55rem 1.25rem;border-radius:20px;z-index:999;border:1px solid var(--border2);transition:opacity .2s;pointer-events:none';
    document.body.appendChild(t);
  }
  t.textContent = msg;
  t.style.opacity = '1';
  clearTimeout(t._t);
  t._t = setTimeout(()=>{ t.style.opacity = '0'; }, 2200);
}

function showCalcError(msg){
  let err = document.getElementById('calc-inline-err');
  if(!err){
    const btn = document.querySelector('#calc-widget .calc-btn');
    if(btn){
      err = document.createElement('div');
      err.id = 'calc-inline-err';
      err.className = 'field-error';
      btn.insertAdjacentElement('afterend', err);
    }
  }
  if(err) err.textContent = msg || '';
  if(msg) toast(msg);
}

function parseLocalDate(str){
  if(!str || !/^\d{4}-\d{2}-\d{2}$/.test(str)) return null;
  const [y, m, d] = str.split('-').map(Number);
  const dt = new Date(y, m - 1, d);
  return isNaN(dt.getTime()) ? null : dt;
}

function todayISO(){
  const n = new Date();
  return n.getFullYear() + '-' + String(n.getMonth()+1).padStart(2,'0') + '-' + String(n.getDate()).padStart(2,'0');
}

function shareResult(title, valId, sub){
  const val = document.getElementById(valId);
  if(!val) return;
  const url = buildShareURL();
  const text = `${title}: ${val.textContent || ''}${sub ? ' ('+sub+')' : ''} — ${url}`;
  navigator.clipboard.writeText(text).then(()=>toast('Summary & link copied!')).catch(()=>toast('Could not copy'));
}

function buildShareURL(){
  const url = new URL(window.location.href);
  const params = new URLSearchParams();
  if(activeCur) params.set('cur', activeCur);
  document.querySelectorAll('#calc-widget input, #calc-widget select').forEach(el => {
    if(el.id && el.type !== 'button' && el.value !== '') params.set(el.id, el.value);
  });
  url.search = '';
  url.hash = params.toString();
  return url.toString();
}

function copyDeepLink(){
  const link = buildShareURL();
  navigator.clipboard.writeText(link).then(()=>toast('Link copied!')).catch(()=>{});
}

function applyURLParams(){
  const params = SHARED_PARAMS;
  let hasParams = false;
  if(params.get('cur') && CURRENCIES[params.get('cur')]){
    activeCur = params.get('cur');
    const sel = document.getElementById('global-cur');
    if(sel) sel.value = activeCur;
    document.querySelectorAll('.cur-sym').forEach(el => el.textContent = CURRENCIES[activeCur].sym);
  }
  params.forEach((val, key) => {
    const el = document.getElementById(key);
    if(el && el.tagName){
      el.value = val;
      hasParams = true;
    }
  });
  return hasParams;
}

/* ══════════════════════════════════════════════
   CALCULATOR FUNCTIONS (ALL 33)
══════════════════════════════════════════════ */

/* 1. AGE */
function calcAge(){
  const dob = parseLocalDate(document.getElementById('dob').value);
  const to = parseLocalDate(document.getElementById('calcDate').value);
  if(!dob || !to || dob > to){ showCalcError('Please enter a Date of Birth on or before the target date.'); return; }
  showCalcError('');
  let y = to.getFullYear() - dob.getFullYear();
  let m = to.getMonth() - dob.getMonth();
  let d = to.getDate() - dob.getDate();
  if(d < 0){
    /* Count the days from the last monthly anniversary. If that month was too short to have one (the 31st, or
       29 February), it counts from the 1st of the next month. */
    m--;
    const lastDay = new Date(to.getFullYear(), to.getMonth(), 0).getDate();
    const since = dob.getDate() > lastDay ? new Date(to.getFullYear(), to.getMonth(), 1) : new Date(to.getFullYear(), to.getMonth() - 1, dob.getDate());
    d = Math.round((to - since) / 86400000);
  }
  if(m < 0){ y--; m += 12; }
  const totalDays = Math.round((to - dob) / 86400000);
  let nextB = new Date(to.getFullYear(), dob.getMonth(), dob.getDate());
  if(nextB < to) nextB = new Date(to.getFullYear() + 1, dob.getMonth(), dob.getDate());
  const daysUntil = Math.round((nextB - to) / 86400000);
  document.getElementById('age-main').textContent = `${y} yrs, ${m} mos, ${d} days`;
  document.getElementById('age-sub').textContent = 'Born ' + dob.toLocaleDateString('en-US',{weekday:'long',year:'numeric',month:'long',day:'numeric'});
  document.getElementById('age-months').textContent = (y*12 + m).toLocaleString();
  document.getElementById('age-days').textContent = totalDays.toLocaleString();
  document.getElementById('age-next').textContent = nextB.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'});
  document.getElementById('age-until').textContent = daysUntil === 0 ? 'Today! 🎂' : daysUntil + ' days';
  document.getElementById('age-res').classList.add('on');
}

/* 2. BMI */
let bmiUnit = 'metric';
function setBMIUnit(u){
  bmiUnit = u;
  document.getElementById('bmi-m').classList.toggle('on', u==='metric');
  document.getElementById('bmi-i').classList.toggle('on', u==='imperial');
  document.getElementById('bmi-wu').textContent = u==='metric' ? 'kg' : 'lbs';
  document.getElementById('bmi-hu').textContent = u==='metric' ? 'cm' : 'inches';
  const wEl = document.getElementById('bmi-weight'), hEl = document.getElementById('bmi-height');
  if(u==='imperial' && wEl.value === '70' && hEl.value === '172'){ wEl.value = '154'; hEl.value = '68'; }
  else if(u==='metric' && wEl.value === '154' && hEl.value === '68'){ wEl.value = '70'; hEl.value = '172'; }
  calcBMI();
}
function calcBMI(){
  let w = parseFloat(document.getElementById('bmi-weight').value);
  let h = parseFloat(document.getElementById('bmi-height').value);
  if(!w || !h || w <= 0 || h <= 0){ showCalcError('Enter positive values for weight and height.'); return; }
  showCalcError('');
  if(bmiUnit === 'imperial'){ w *= 0.45359237; h *= 2.54; }
  const hm = h / 100, bmi = w / (hm * hm);
  let cat, pct;
  if(bmi < 18.5){ cat='Underweight'; pct = Math.max(4, (bmi/18.5)*25); }
  else if(bmi < 25){ cat='Normal weight'; pct = 25 + ((bmi-18.5)/6.5)*25; }
  else if(bmi < 30){ cat='Overweight'; pct = 50 + ((bmi-25)/5)*25; }
  else { cat='Obese'; pct = Math.min(96, 75 + ((bmi-30)/10)*25); }
  const low = 18.5 * hm * hm, high = 24.9 * hm * hm;
  const fmtW = v => bmiUnit==='metric' ? v.toFixed(1)+' kg' : (v/0.45359237).toFixed(1)+' lbs';
  document.getElementById('bmi-main').textContent = bmi.toFixed(1);
  document.getElementById('bmi-cat').textContent = cat;
  document.getElementById('bmi-val').textContent = bmi.toFixed(1) + ' kg/m²';
  document.getElementById('bmi-cat2').textContent = cat;
  document.getElementById('bmi-range').textContent = fmtW(low) + ' – ' + fmtW(high);
  document.getElementById('bmi-diff').textContent = w < low ? fmtW(low-w)+' below normal' : w > high ? fmtW(w-high)+' above normal' : 'Within healthy range ✓';
  const mk = document.getElementById('bmi-marker');
  if(mk){ mk.style.display = 'block'; mk.style.left = pct + '%'; }
  document.getElementById('bmi-res').classList.add('on');
}

/* 3. EMI */
function calcEMI(){
  const p = parseFloat(document.getElementById('emi-p').value);
  const annualR = parseFloat(document.getElementById('emi-r').value);
  const yrs = parseFloat(document.getElementById('emi-n').value);
  if(!p || p <= 0 || isNaN(annualR) || annualR < 0 || !yrs || yrs <= 0){ showCalcError('Enter a valid loan amount, interest rate, and tenure.'); return; }
  showCalcError('');
  const n = yrs * 12;
  const r = annualR / 12 / 100;
  const emi = r === 0 ? p / n : p * (r * Math.pow(1+r, n)) / (Math.pow(1+r, n) - 1);
  const tot = emi * n, int = tot - p;
  const pPct = Math.round((p / tot) * 100);
  document.getElementById('emi-main').textContent = fmtMoney(Math.round(emi));
  document.getElementById('emi-pr').textContent = fmtMoney(Math.round(p));
  document.getElementById('emi-int').textContent = fmtMoney(Math.round(int));
  document.getElementById('emi-tot').textContent = fmtMoney(Math.round(tot));
  document.getElementById('emi-pct').textContent = ((int/tot)*100).toFixed(1) + '%';
  document.getElementById('emi-p-bar').style.width = pPct + '%';
  document.getElementById('emi-i-bar').style.width = (100 - pPct) + '%';
  document.getElementById('emi-res').classList.add('on');
}

/* 4. GPA */
let gpaScale = 4;
function setGPAScale(s){
  gpaScale = s;
  document.getElementById('gpa-s4').classList.toggle('on', s===4);
  document.getElementById('gpa-s10').classList.toggle('on', s===10);
  document.querySelectorAll('.gpa-g').forEach((el, idx) => {
    el.max = s;
    const defaults4 = ['3.8','3.5','4.0','3.3'], defaults10 = ['9.0','8.5','9.5','8.0'];
    el.value = s===4 ? (defaults4[idx]||'3.5') : (defaults10[idx]||'8.5');
  });
  calcGPA();
}
function gpaRowHTML(subj='', grade='', cr='3'){
  return `<div class="gpa-row" style="display:grid;grid-template-columns:1fr 90px 80px;gap:6px;margin-bottom:6px">
    <input type="text" value="${subj}" placeholder="Course name" aria-label="Course name">
    <input type="number" value="${grade}" placeholder="${gpaScale===4?'3.7':'8.5'}" min="0" max="${gpaScale}" step="0.1" class="gpa-g" aria-label="Grade points">
    <input type="number" value="${cr}" placeholder="Cr" min="0.5" max="10" step="0.5" class="gpa-c" aria-label="Credits">
  </div>`;
}
function initGPARows(){
  const el = document.getElementById('gpa-rows');
  if(!el || el.children.length > 0) return;
  el.innerHTML = gpaRowHTML('Mathematics','3.8','4') + gpaRowHTML('Computer Science','4.0','4') + gpaRowHTML('Economics','3.5','3') + gpaRowHTML('Writing Seminar','3.7','3');
}
function addGPARow(){
  const el = document.getElementById('gpa-rows');
  if(el){ const d = document.createElement('div'); d.innerHTML = gpaRowHTML('','','3'); el.appendChild(d.firstChild); }
}
function calcGPA(){
  let qp = 0, cr = 0;
  document.querySelectorAll('.gpa-row').forEach(r => {
    const g = parseFloat(r.querySelector('.gpa-g').value);
    const c = parseFloat(r.querySelector('.gpa-c').value);
    if(!isNaN(g) && !isNaN(c) && c > 0 && g >= 0 && g <= gpaScale){ qp += g * c; cr += c; }
  });
  if(!cr){ showCalcError('Enter at least one valid grade (0–'+gpaScale+') and credit weight.'); return; }
  showCalcError('');
  const gpa = qp / cr;
  /* The letter whose grade points are closest to the average */
  const letters = gpaScale === 4
    ? [['A',4],['A-',3.7],['B+',3.3],['B',3],['B-',2.7],['C+',2.3],['C',2],['C-',1.7],['D+',1.3],['D',1],['F',0]]
    : [['O',10],['A+',9],['A',8],['B+',7],['B',6],['C',5],['P',4],['F',0]];
  const letter = letters.reduce((a, b) => Math.abs(b[1] - gpa) < Math.abs(a[1] - gpa) - 1e-9 ? b : a)[0];
  document.getElementById('gpa-main').textContent = gpa.toFixed(2) + ' / ' + gpaScale.toFixed(1);
  document.getElementById('gpa-grade').textContent = 'Closest letter grade: ' + letter;
  document.getElementById('gpa-cr').textContent = cr;
  document.getElementById('gpa-let').textContent = letter;
  document.getElementById('gpa-res').classList.add('on');
}

/* 5. TIP */
function calcTip(){
  const bill = parseFloat(document.getElementById('tip-bill').value);
  const pct = parseFloat(document.getElementById('tip-pct').value);
  const ppl = parseInt(document.getElementById('tip-ppl').value) || 1;
  if(isNaN(bill) || bill <= 0){ showCalcError('Enter a positive bill amount.'); return; }
  showCalcError('');
  const tip = bill * pct / 100, tot = bill + tip;
  document.getElementById('tip-main').textContent = fmtMoney(tot / ppl, 2);
  document.getElementById('tip-amt').textContent = fmtMoney(tip, 2);
  document.getElementById('tip-tpp').textContent = fmtMoney(tip / ppl, 2);
  document.getElementById('tip-bpp').textContent = fmtMoney(bill / ppl, 2);
  document.getElementById('tip-tot').textContent = fmtMoney(tot, 2);
  document.getElementById('tip-res').classList.add('on');
}

/* 6. LOVE */
function calcLove(){
  const n1 = document.getElementById('love-n1').value.trim();
  const n2 = document.getElementById('love-n2').value.trim();
  if(!n1 || !n2){ showCalcError('Enter both names to test compatibility.'); return; }
  showCalcError('');
  const pair = [n1.toLowerCase(), n2.toLowerCase()].sort().join('|');
  let hash = 0;
  for(const c of pair) hash = ((hash << 5) - hash + c.charCodeAt(0)) | 0;
  const score = (Math.abs(hash) % 41) + 56;
  const msg = score>=90?'Cosmic match! Uncanny chemistry.':score>=78?'Strong harmony & shared wavelength.':score>=66?'Warm potential — communication makes it shine.':'Playful opposites — keeps life interesting!';
  const verdict = score>=90?'Soulmates':score>=78?'Great Match':score>=66?'Good Match':'Spark Potential';
  document.getElementById('love-main').textContent = score + '%';
  document.getElementById('love-msg').textContent = msg;
  document.getElementById('love-bar').style.width = score + '%';
  document.getElementById('love-score').textContent = score + '%';
  document.getElementById('love-verdict').textContent = verdict;
  document.getElementById('love-res').classList.add('on');
}

/* 7. PERCENT */
function renderPctMode(){
  const m = document.getElementById('pct-mode').value;
  const inp = (id, lbl, val) => `<div class="field-group"><label class="field-label" for="${id}">${lbl}</label><input type="number" id="${id}" value="${val}" step="any"></div>`;
  const f = document.getElementById('pct-fields');
  if(!f) return;
  if(m==='of') f.innerHTML = inp('pct-a','Percentage (%)','18') + inp('pct-b','Base Value','250');
  else if(m==='is') f.innerHTML = inp('pct-a','Part Value (X)','45') + inp('pct-b','Total Value (Y)','180');
  else if(m==='change') f.innerHTML = inp('pct-a','Original Value (Old)','120') + inp('pct-b','New Value','156');
  else f.innerHTML = inp('pct-a','Starting Value','500') + inp('pct-b','Percentage to Add (%)','15');
  calcPct();
}
function calcPct(){
  const m = document.getElementById('pct-mode').value;
  const a = parseFloat(document.getElementById('pct-a').value);
  const b = parseFloat(document.getElementById('pct-b').value);
  if(isNaN(a) || isNaN(b)){ showCalcError('Enter numeric values in both fields.'); return; }
  if((m==='is' && b===0) || (m==='change' && a===0)){ showCalcError('Denominator cannot be zero.'); return; }
  showCalcError('');
  let res, sub;
  if(m==='of'){ res=(a/100)*b; sub=`${a}% of ${b} = ${parseFloat(res.toFixed(4))}`; }
  else if(m==='is'){ res=(a/b)*100; sub=`${a} is ${res.toFixed(2)}% of ${b}`; }
  else if(m==='change'){ res=((b-a)/Math.abs(a))*100; sub=`${res>=0?'+':''}${res.toFixed(2)}% change from ${a} to ${b}`; }
  else { res=a*(1+b/100); sub=`${a} increased by ${b}% = ${parseFloat(res.toFixed(4))}`; }
  document.getElementById('pct-main').textContent = (m==='of'||m==='increase') ? parseFloat(res.toFixed(4)).toLocaleString() : res.toFixed(2)+'%';
  document.getElementById('pct-sub').textContent = sub;
  document.getElementById('pct-res').classList.add('on');
}

/* 8. DISCOUNT */
function calcDiscount(){
  const price = parseFloat(document.getElementById('disc-price').value);
  const pct = parseFloat(document.getElementById('disc-pct').value);
  if(isNaN(price) || price <= 0 || isNaN(pct) || pct < 0 || pct > 100){ showCalcError('Enter a positive price and a discount between 0% and 100%.'); return; }
  showCalcError('');
  const amt = price * pct / 100, finalP = price - amt;
  document.getElementById('disc-main').textContent = fmtMoney(finalP, 2);
  document.getElementById('disc-save').textContent = fmtMoney(amt, 2) + ' (' + pct + '% off)';
  document.getElementById('disc-amt').textContent = fmtMoney(amt, 2);
  document.getElementById('disc-res').classList.add('on');
}

/* 9. CALORIE / TDEE */
let calGender = 'male';
function setCalGender(g){
  calGender = g;
  document.getElementById('cal-m').classList.toggle('on', g==='male');
  document.getElementById('cal-f').classList.toggle('on', g==='female');
  calcCalorie();
}
function calcCalorie(){
  const age = parseFloat(document.getElementById('cal-age').value);
  const w = parseFloat(document.getElementById('cal-wt').value);
  const h = parseFloat(document.getElementById('cal-ht').value);
  const act = parseFloat(document.getElementById('cal-act').value);
  if(!age || !w || !h){ showCalcError('Enter age, weight, and height.'); return; }
  showCalcError('');
  const bmr = calGender==='male' ? (10*w)+(6.25*h)-(5*age)+5 : (10*w)+(6.25*h)-(5*age)-161;
  const tdee = Math.round(bmr * act);
  document.getElementById('cal-main').textContent = tdee.toLocaleString() + ' kcal/day';
  document.getElementById('cal-bmr').textContent = Math.round(bmr).toLocaleString() + ' kcal';
  /* Never suggest less than the usual safe minimum, or a "deficit" that is no deficit */
  const floor = calGender==='male' ? 1500 : 1200;
  const lose = cut => tdee <= floor ? 'Ask a doctor first' : tdee - cut < floor ? floor.toLocaleString() + ' kcal (minimum)' : (tdee - cut).toLocaleString() + ' kcal';
  document.getElementById('cal-lose1').textContent = lose(500);
  document.getElementById('cal-lose2').textContent = lose(1000);
  document.getElementById('cal-gain').textContent = (tdee + 350).toLocaleString() + ' kcal';
  document.getElementById('cal-res').classList.add('on');
}

/* 10. COMPOUND INTEREST */
function calcCompound(){
  const p = parseFloat(document.getElementById('ci-p').value);
  const r = parseFloat(document.getElementById('ci-r').value) / 100;
  const t = parseFloat(document.getElementById('ci-t').value);
  const n = parseFloat(document.getElementById('ci-n').value);
  if(!p || p <= 0 || isNaN(r) || r < 0 || !t || t <= 0){ showCalcError('Enter positive principal, rate, and years.'); return; }
  showCalcError('');
  const A = p * Math.pow(1 + r/n, n*t), int = A - p;
  const pPct = Math.round((p / A) * 100);
  document.getElementById('ci-main').textContent = fmtMoney(Math.round(A));
  document.getElementById('ci-mult').textContent = (A / p).toFixed(2) + '×';
  document.getElementById('ci-eff').textContent = ((Math.pow(1 + r/n, n) - 1) * 100).toFixed(2) + '%';
  document.getElementById('ci-pv').textContent = fmtMoney(Math.round(p));
  document.getElementById('ci-iv').textContent = fmtMoney(Math.round(int));
  document.getElementById('ci-p-bar').style.width = pPct + '%';
  document.getElementById('ci-i-bar').style.width = (100 - pPct) + '%';
  document.getElementById('ci-res').classList.add('on');
}

/* 11. SIP */
function calcSIP(){
  const P = parseFloat(document.getElementById('sip-a').value);
  const annualR = parseFloat(document.getElementById('sip-r').value);
  const yrs = parseFloat(document.getElementById('sip-t').value);
  if(!P || P <= 0 || isNaN(annualR) || annualR <= 0 || !yrs || yrs <= 0){ showCalcError('Enter monthly investment, return rate, and period.'); return; }
  showCalcError('');
  const r = annualR / 100 / 12, n = yrs * 12;
  const FV = P * ((Math.pow(1+r, n) - 1) / r) * (1 + r);
  const inv = P * n, ret = FV - inv;
  const invPct = Math.round((inv / FV) * 100);
  document.getElementById('sip-main').textContent = fmtMoney(Math.round(FV));
  document.getElementById('sip-inv').textContent = fmtMoney(Math.round(inv));
  document.getElementById('sip-ratio').textContent = (FV / inv).toFixed(2) + '×';
  document.getElementById('sip-iv').textContent = fmtMoney(Math.round(inv));
  document.getElementById('sip-rv').textContent = fmtMoney(Math.round(ret));
  document.getElementById('sip-inv-bar').style.width = invPct + '%';
  document.getElementById('sip-ret-bar').style.width = (100 - invPct) + '%';
  document.getElementById('sip-res').classList.add('on');
}

/* 12. SLEEP */
let sleepMode = 'wake';
function setSleepMode(m){
  sleepMode = m;
  document.getElementById('slp-wake').classList.toggle('on', m==='wake');
  document.getElementById('slp-bed').classList.toggle('on', m==='bed');
  const tf = document.getElementById('slp-time-field');
  if(tf) tf.style.display = m==='wake' ? '' : 'none';
  calcSleep();
}
function calcSleep(){
  const fall = parseInt(document.getElementById('slp-fall').value) || 14;
  let baseMin;
  if(sleepMode === 'wake'){
    const t = document.getElementById('slp-time').value;
    if(!t){ showCalcError('Select a wake-up time.'); return; }
    const [h, m] = t.split(':').map(Number);
    baseMin = h * 60 + m;
    document.getElementById('slp-heading').textContent = `Recommended bedtimes to wake refreshed at ${t}:`;
  } else {
    const now = new Date();
    baseMin = now.getHours() * 60 + now.getMinutes();
    document.getElementById('slp-heading').textContent = 'Recommended wake-up times if you lie down now:';
  }
  showCalcError('');
  const cycles=[6,5,4,3], labels=['9 hrs · 6 full cycles','7.5 hrs · 5 full cycles','6 hrs · 4 full cycles','4.5 hrs · 3 cycles'];
  const quality=['Ideal Recovery','Optimal Daily','Minimum Full','Power Recovery'];
  const container = document.getElementById('slp-times');
  container.innerHTML = cycles.map((c,i)=>{
    const mins = sleepMode==='wake' ? baseMin - (c*90 + fall) : baseMin + (c*90 + fall);
    const total = ((mins % 1440) + 1440) % 1440;
    const hh = Math.floor(total/60)%24, mm = total%60;
    const ampm = hh >= 12 ? 'PM' : 'AM';
    const h12 = hh % 12 || 12;
    const timeStr = `${h12}:${String(mm).padStart(2,'0')} ${ampm}`;
    return `<div style="display:flex;align-items:center;justify-content:space-between;background:var(--surface);border:1px solid var(--border);border-radius:var(--radius-sm);padding:.75rem 1rem">
      <div><div style="font-family:var(--font-serif);font-size:21px;font-weight:700;color:var(--ink)">${timeStr}</div><div style="font-size:11.5px;color:var(--ink3)">${labels[i]} (incl. ${fall}m sleep latency)</div></div>
      <span class="cc-badge ${i<2?'badge-hot':'badge-new'}">${quality[i]}</span>
    </div>`;
  }).join('');
  document.getElementById('slp-res').classList.add('on');
}

/* 13. IDEAL WEIGHT */
let iwGender = 'male';
function setIWGender(g){
  iwGender = g;
  document.getElementById('iw-m').classList.toggle('on', g==='male');
  document.getElementById('iw-f').classList.toggle('on', g==='female');
  calcIdeal();
}
function calcIdeal(){
  const h = parseFloat(document.getElementById('iw-ht').value);
  if(!h || h < 120 || h > 240){ showCalcError('Enter a height between 120 cm and 240 cm.'); return; }
  showCalcError('');
  const hIn = h / 2.54, ex = Math.max(0, hIn - 60);
  let rob, mil, dev, ham;
  if(iwGender === 'male'){ rob=52+1.9*ex; mil=56.2+1.41*ex; dev=50+2.3*ex; ham=48+2.7*ex; }
  else { rob=49+1.7*ex; mil=53.1+1.36*ex; dev=45.5+2.3*ex; ham=45.5+2.2*ex; }
  const avg = (rob + mil + dev + ham) / 4;
  const fmt = v => v.toFixed(1) + ' kg';
  document.getElementById('iw-main').textContent = fmt(avg);
  document.getElementById('iw-rob').textContent = fmt(rob);
  document.getElementById('iw-mil').textContent = fmt(mil);
  document.getElementById('iw-dev').textContent = fmt(dev);
  document.getElementById('iw-ham').textContent = fmt(ham);
  document.getElementById('iw-res').classList.add('on');
}

/* 14. WATER */
function calcWater(){
  const w = parseFloat(document.getElementById('wat-wt').value);
  const act = parseFloat(document.getElementById('wat-act').value);
  const clim = parseFloat(document.getElementById('wat-clim').value);
  if(!w || w <= 0){ showCalcError('Enter a valid body weight.'); return; }
  showCalcError('');
  const base = w * 0.035, extra = (act + clim) * 0.5, tot = base + extra;
  document.getElementById('wat-main').textContent = tot.toFixed(2) + ' L / day';
  document.getElementById('wat-gl').textContent = Math.ceil(tot / 0.25) + ' glasses (250 ml)';
  document.getElementById('wat-ml').textContent = Math.round(tot * 1000).toLocaleString() + ' ml';
  document.getElementById('wat-base').textContent = base.toFixed(2) + ' L';
  document.getElementById('wat-extra').textContent = '+' + extra.toFixed(2) + ' L';
  document.getElementById('wat-res').classList.add('on');
}

/* 15. DATE */
let dateMode = 'between';
function setDateMode(m){
  dateMode = m;
  document.getElementById('dt-btn-btw').classList.toggle('on', m==='between');
  document.getElementById('dt-btn-add').classList.toggle('on', m==='add');
  document.getElementById('dt-between-fields').style.display = m==='between' ? '' : 'none';
  document.getElementById('dt-add-fields').style.display = m==='add' ? '' : 'none';
  calcDate();
}
function calcDate(){
  if(dateMode === 'between'){
    const s = parseLocalDate(document.getElementById('dt-start').value);
    const e = parseLocalDate(document.getElementById('dt-end').value);
    if(!s || !e){ showCalcError('Select both start and end dates.'); return; }
    showCalcError('');
    const days = Math.round(Math.abs(e - s) / 86400000);
    let wkd = 0, wkn = 0;
    const cur = new Date(Math.min(s.getTime(), e.getTime()));
    for(let i=0; i<days; i++){ const d=cur.getDay(); if(d===0||d===6) wkn++; else wkd++; cur.setDate(cur.getDate()+1); }
    document.getElementById('dt-main').textContent = days.toLocaleString() + ' days';
    document.getElementById('dt-sub').textContent = `${s.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})} → ${e.toLocaleDateString('en-US',{month:'short',day:'numeric',year:'numeric'})}`;
    document.getElementById('dt-wks').textContent = (days / 7).toFixed(1) + ' wks';
    document.getElementById('dt-mos').textContent = (days / 30.4375).toFixed(1) + ' mos';
    document.getElementById('dt-wkd').textContent = wkd.toLocaleString();
    document.getElementById('dt-wkn').textContent = wkn.toLocaleString();
  } else {
    const base = parseLocalDate(document.getElementById('dt-base').value);
    const add = parseInt(document.getElementById('dt-add-val').value);
    if(!base || isNaN(add)){ showCalcError('Select a start date and number of days.'); return; }
    showCalcError('');
    const res = new Date(base.getFullYear(), base.getMonth(), base.getDate() + add);
    document.getElementById('dt-main').textContent = res.toLocaleDateString('en-US',{weekday:'short',year:'numeric',month:'short',day:'numeric'});
    document.getElementById('dt-sub').textContent = (add>=0?'Adding ':'Subtracting ') + Math.abs(add) + ' calendar days';
    document.getElementById('dt-wks').textContent = (Math.abs(add)/7).toFixed(1) + ' wks';
    document.getElementById('dt-mos').textContent = (Math.abs(add)/30.4375).toFixed(1) + ' mos';
    document.getElementById('dt-wkd').textContent = '—';
    document.getElementById('dt-wkn').textContent = '—';
  }
  document.getElementById('dt-res').classList.add('on');
}

/* 16. CGPA */
function calcCGPA(){
  const cgpa = parseFloat(document.getElementById('cgpa-v').value);
  const formula = document.getElementById('cgpa-f').value;
  const maxScale = formula === '20' ? 5 : 10;
  if(isNaN(cgpa) || cgpa <= 0 || cgpa > maxScale){ showCalcError(`Enter a valid CGPA between 0.1 and ${maxScale}.0.`); return; }
  showCalcError('');
  let pct;
  if(formula === 'vtu') pct = (cgpa - 0.75) * 10;
  else if(formula === 'gtu') pct = (cgpa - 0.5) * 10;
  else if(formula === 'vtu22') pct = cgpa * 10;
  else if(formula === 'mumbai') pct = 7.1 * cgpa + 11;
  /* Circular Exam/ENGG./720 of 2015: the answer goes up to the next whole number */
  else if(formula === 'mumbai-eng') pct = Math.ceil((cgpa < 7 ? 7.1 : 7.4) * cgpa + 12 - 1e-9);
  else if(formula === 'du') pct = cgpa * 9.5;
  else pct = cgpa * parseFloat(formula);
  pct = Math.min(100, Math.max(0, pct));
  /* VTU and GTU publish their own class limits; elsewhere these are only the usual ones */
  const own = /^(vtu|gtu)/.test(formula);
  const limits = formula.startsWith('vtu') ? [70,60,50] : formula === 'gtu' ? [66,60,50] : [75,60,50];
  const i = limits.findIndex(x => pct >= x - 1e-9);
  const grade = formula.startsWith('mumbai') ? 'For results before 1 January 2026' : (own ? '' : 'Usually ') + (i < 0 ? 'Pass Class' : ['First Class with Distinction','First Class','Second Class'][i]);
  document.getElementById('cgpa-main').textContent = pct.toFixed(2) + '%';
  document.getElementById('cgpa-grade').textContent = grade;
  document.getElementById('cgpa-inp').textContent = cgpa.toFixed(2) + ' / ' + maxScale;
  document.getElementById('cgpa-pct').textContent = pct.toFixed(2) + '%';
  document.getElementById('cgpa-res').classList.add('on');
}

/* 17. ROI */
function calcROI(){
  const cost = parseFloat(document.getElementById('roi-c').value);
  const ret = parseFloat(document.getElementById('roi-r').value);
  const yrs = parseFloat(document.getElementById('roi-t').value) || 0;
  if(isNaN(cost) || cost <= 0 || isNaN(ret) || ret < 0){ showCalcError('Enter positive initial investment and final value.'); return; }
  showCalcError('');
  const profit = ret - cost, roi = (profit / cost) * 100;
  const ann = (yrs > 0 && ret > 0) ? (Math.pow(ret / cost, 1 / yrs) - 1) * 100 : null;
  /* Years to double at the same yearly rate, or a plain note when that can't be shown */
  const verdict = ann === null ? 'Add the years' : ann <= 0 ? 'Not growing' : (Math.log(2) / Math.log(1 + ann / 100)).toFixed(1) + ' years';
  document.getElementById('roi-main').textContent = (roi>=0?'+':'') + roi.toFixed(2) + '%';
  document.getElementById('roi-profit').textContent = (profit>=0?'+':'') + fmtMoney(profit);
  document.getElementById('roi-pct').textContent = roi.toFixed(2) + '%';
  document.getElementById('roi-ann').textContent = ann !== null ? ann.toFixed(2) + '% CAGR' : '—';
  document.getElementById('roi-verd').textContent = verdict;
  document.getElementById('roi-res').classList.add('on');
}

/* 18. CURRENCY */
const CUR_META = {USD:{s:'$'},EUR:{s:'€'},GBP:{s:'£'},INR:{s:'₹'},JPY:{s:'¥'},AUD:{s:'A$'},CAD:{s:'C$'},CHF:{s:'Fr'},CNY:{s:'¥'},HKD:{s:'HK$'},SGD:{s:'S$'},AED:{s:'AED '},SAR:{s:'SAR '},MYR:{s:'RM'},THB:{s:'฿'},KRW:{s:'₩'},MXN:{s:'MX$'},BRL:{s:'R$'},ZAR:{s:'R'},NOK:{s:'kr '},SEK:{s:'kr '},NZD:{s:'NZ$'},TRY:{s:'₺'},IDR:{s:'Rp '},PKR:{s:'₨ '},BDT:{s:'৳'},NPR:{s:'₨ '},QAR:{s:'QR '},OMR:{s:'OMR '},TWD:{s:'NT$'}};
/* Units per US dollar. Refresh with scripts/update_fx.py; the page and the apps show the date. */
const FX_DATE = '17 December 2026';
const FX_RATES = {USD:1,EUR:0.93362,GBP:0.78282,INR:92.301,JPY:161.19,AUD:1.5527,CAD:1.4438,CHF:0.86845,CNY:6.7051,HKD:7.8334,SGD:1.3017,AED:3.6725,SAR:3.75,MYR:4.1825,THB:34.035,KRW:1344.6,MXN:19.857,BRL:5.7207,ZAR:17.679,NOK:10.046,SEK:10.583,NZD:1.8739,TRY:51.307,IDR:18448,PKR:276.3,BDT:125,NPR:147.68,QAR:3.64,OMR:0.3845,TWD:33.1};
function initCur(){
  const codes = Object.keys(CUR_META);
  const home = activeCur !== 'USD' && CUR_META[activeCur] ? activeCur : 'EUR';
  ['cur-from','cur-to'].forEach((id, idx) => {
    const sel = document.getElementById(id);
    if(!sel || sel.options.length > 0) return;
    sel.innerHTML = codes.map(c=>`<option value="${c}"${(idx===0?c==='USD':c===home)?' selected':''}>${c}</option>`).join('');
  });
  liveCur();
}
function liveCur(){
  const amtEl = document.getElementById('cur-amt');
  const fromEl = document.getElementById('cur-from');
  const toEl = document.getElementById('cur-to');
  if(!amtEl || !fromEl || !toEl) return;
  const amt = parseFloat(amtEl.value) || 0;
  const from = fromEl.value || 'USD', to = toEl.value || 'INR';
  const rate = (1 / FX_RATES[from]) * FX_RATES[to];
  const conv = amt * rate;
  const fmtN = (v, code) => v.toLocaleString('en-US',{maximumFractionDigits:['JPY','KRW','IDR'].includes(code)?0:2, minimumFractionDigits:['JPY','KRW','IDR'].includes(code)?0:2});
  const sym = c => (CUR_META[c] && CUR_META[c].s) || '';
  document.getElementById('cur-main').textContent = sym(to) + fmtN(conv, to);
  document.getElementById('cur-sub').textContent = `1 ${from} = ${rate.toFixed(4)} ${to} · 1 ${to} = ${(1/rate).toFixed(4)} ${from}`;
  const majors = ['USD','EUR','GBP','INR','JPY','AED'];
  document.getElementById('cur-grid').innerHTML = majors.filter(c=>c!==from&&c!==to).slice(0,4).map(c=>{
    const r = (1 / FX_RATES[from]) * FX_RATES[c] * amt;
    return `<div class="rp-item"><div class="rp-item-l">${c}</div><div class="rp-item-v">${sym(c)}${fmtN(r,c)}</div></div>`;
  }).join('');
}
function swapCur(){
  const f = document.getElementById('cur-from'), t = document.getElementById('cur-to');
  const tmp = f.value; f.value = t.value; t.value = tmp; liveCur();
}

/* 19. UNIT CONVERTER */
const UNIT_DEFS = {
  weight:{units:['kg','lbs','oz','g','tonnes'],factors:[1,2.20462262,35.2739619,1000,0.001]},
  length:{units:['metres','cm','feet','inches','km','miles'],factors:[1,100,3.2808399,39.3700787,0.001,0.0006213712]},
  temp:{units:['°C','°F','K'],factors:null},
  volume:{units:['Litres','ml','Gallons (US)','Cups (US)','fl oz (US)'],factors:[1,1000,0.26417205,4.2267528,33.8140227]},
  speed:{units:['km/h','mph','m/s','knots'],factors:[1,0.62137119,0.27777778,0.5399568]},
  area:{units:['m²','ft²','Acres','Hectares','km²'],factors:[1,10.7639104,0.0002471054,0.0001,0.000001]}
};
function renderUnitFields(){
  const catEl = document.getElementById('unit-cat');
  if(!catEl) return;
  const def = UNIT_DEFS[catEl.value];
  document.getElementById('unit-fields').innerHTML = `<div class="field-group"><label class="field-label" for="unit-val">Value & Source Unit</label><div style="display:grid;grid-template-columns:1fr 140px;gap:8px"><input type="number" id="unit-val" value="${catEl.value==='temp'?25:10}" step="any" oninput="convertUnits()"><select id="unit-from" aria-label="Source unit" onchange="convertUnits()">${def.units.map(u=>`<option value="${u}">${u}</option>`).join('')}</select></div></div>`;
  convertUnits();
}
function convertUnits(){
  const catEl = document.getElementById('unit-cat');
  const valEl = document.getElementById('unit-val');
  const fromEl = document.getElementById('unit-from');
  const res = document.getElementById('unit-results');
  if(!catEl || !valEl || !fromEl || !res) return;
  const cat = catEl.value, val = parseFloat(valEl.value), from = fromEl.value, def = UNIT_DEFS[cat];
  if(isNaN(val)){ res.innerHTML = '<div style="font-size:13px;color:var(--ink3)">Enter a numeric value above to convert across all units.</div>'; return; }
  let results = [];
  if(cat === 'temp'){
    const c = from==='°C' ? val : from==='°F' ? (val-32)*5/9 : val-273.15;
    results = [{u:'Celsius (°C)',v:parseFloat(c.toFixed(2))},{u:'Fahrenheit (°F)',v:parseFloat((c*9/5+32).toFixed(2))},{u:'Kelvin (K)',v:parseFloat((c+273.15).toFixed(2))}];
  } else {
    const fi = Math.max(0, def.units.indexOf(from));
    const baseVal = val / def.factors[fi];
    results = def.units.map((u,i)=>({u, v:parseFloat((baseVal*def.factors[i]).toPrecision(6))}));
  }
  res.innerHTML = '<div class="rp-grid" style="margin-top:0">' + results.map(r=>`<div class="rp-item"><div class="rp-item-l">${r.u}</div><div class="rp-item-v">${r.v.toLocaleString('en-US',{maximumFractionDigits:6})}</div></div>`).join('') + '</div>';
}

/* 20. LUCKY / NUMEROLOGY */
function calcLucky(){
  const name = document.getElementById('lk-name').value.trim();
  const dob = document.getElementById('lk-dob').value;
  if(!name || !dob){ showCalcError('Enter both full name and date of birth.'); return; }
  showCalcError('');
  const digits = dob.replace(/\D/g,'');
  let lp = 0; for(const c of digits) lp += parseInt(c, 10);
  while(lp > 9 && lp !== 11 && lp !== 22 && lp !== 33){ let s=0; for(const c of String(lp)) s+=parseInt(c,10); lp=s; }
  const pyth = {A:1,B:2,C:3,D:4,E:5,F:6,G:7,H:8,I:9,J:1,K:2,L:3,M:4,N:5,O:6,P:7,Q:8,R:9,S:1,T:2,U:3,V:4,W:5,X:6,Y:7,Z:8};
  let ns = 0; for(const c of name.toUpperCase()) if(pyth[c]) ns += pyth[c];
  while(ns > 9){ let s=0; for(const c of String(ns)) s+=parseInt(c,10); ns=s; }
  const lucky = ((lp + ns - 1) % 9) + 1;
  const colours = ['Crimson Red','Warm Amber','Golden Yellow','Emerald Green','Sky Blue','Deep Indigo','Royal Violet','Rose Quartz','Burnished Gold'];
  const archetypes = {1:'Independent Pioneer',2:'Harmonious Diplomat',3:'Expressive Creator',4:'Master Builder',5:'Dynamic Explorer',6:'Nurturing Guardian',7:'Analytical Seeker',8:'Strategic Executive',9:'Compassionate Visionary',11:'Intuitive Illuminator (Master 11)',22:'Master Architect (Master 22)',33:'Master Teacher (Master 33)'};
  document.getElementById('lk-main').textContent = 'Life Path ' + lp;
  document.getElementById('lk-desc').textContent = archetypes[lp] || archetypes[((lp-1)%9)+1];
  document.getElementById('lk-life').textContent = lp;
  document.getElementById('lk-lucky').textContent = lucky;
  document.getElementById('lk-namenum').textContent = ns || '—';
  document.getElementById('lk-colour').textContent = colours[lucky - 1];
  document.getElementById('lk-res').classList.add('on');
}

/* 21. COMPATIBILITY QUIZ (WYR) — FIXED 2-COL LAYOUT */
const WYR_QS = [
  {q:'Ideal Friday evening?',opts:['Cozy night in','Out with friends']},
  {q:'Natural daily rhythm?',opts:['Early bird','Night owl']},
  {q:'Vacation style?',opts:['Planned itinerary','Spontaneous adventure']},
  {q:'Handling disagreements?',opts:['Talk it out right away','Cool off & reflect first']},
  {q:'Money mindset?',opts:['Save & invest first','Enjoy experiences now']}
];
let wyrA1 = [0,0,1,0,0], wyrA2 = [0,1,1,0,0];
function initWYR(){
  const container = document.getElementById('wyr-qs');
  if(!container) return;
  container.innerHTML = `<div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px;margin-bottom:.5rem;font-family:var(--font-mono);font-size:10px;text-transform:uppercase;letter-spacing:.08em;color:var(--ink3)"><div>Partner A (You)</div><div>Partner B</div></div>` +
    WYR_QS.map((q,i)=>`<div style="margin-bottom:1rem;padding-bottom:1rem;border-bottom:1px solid var(--border)">
      <div style="font-size:13px;font-weight:700;color:var(--ink);margin-bottom:8px">${i+1}. ${q.q}</div>
      <div style="display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px">
        <div class="toggle-group" style="margin-bottom:0">${q.opts.map((o,j)=>`<button type="button" class="tg-btn${wyrA1[i]===j?' on':''}" id="wyr-${i}-0-${j}" onclick="setWYR(${i},0,${j})">${o}</button>`).join('')}</div>
        <div class="toggle-group" style="margin-bottom:0">${q.opts.map((o,j)=>`<button type="button" class="tg-btn${wyrA2[i]===j?' on':''}" id="wyr-${i}-1-${j}" onclick="setWYR(${i},1,${j})">${o}</button>`).join('')}</div>
      </div>
    </div>`).join('');
  calcWYR();
}
function setWYR(qi, person, ans){
  if(person===0) wyrA1[qi]=ans; else wyrA2[qi]=ans;
  [0,1].forEach(j => {
    const btn = document.getElementById(`wyr-${qi}-${person}-${j}`);
    if(btn) btn.classList.toggle('on', j===ans);
  });
  calcWYR();
}
function calcWYR(){
  let matches = 0;
  wyrA1.forEach((a,i)=>{ if(a === wyrA2[i]) matches++; });
  const score = Math.round((matches / WYR_QS.length) * 100);
  const msgs = ['Complementary opposites — balance through contrast!','Healthy variety with room for discovery.','Balanced partnership — aligned on key habits!','Highly aligned lifestyle & communication!','100% in sync — effortless wavelength!'];
  document.getElementById('wyr-main').textContent = score + '%';
  document.getElementById('wyr-msg').textContent = msgs[Math.min(4, Math.floor(score / 22))];
  document.getElementById('wyr-bar').style.width = score + '%';
  document.getElementById('wyr-matches').textContent = matches + ' of ' + WYR_QS.length;
  document.getElementById('wyr-score').textContent = score + '%';
  document.getElementById('wyr-res').classList.add('on');
}

/* 22. ZODIAC — FIXED SUN SIGN BOUNDARIES & TIMEZONE PARSING */
const SIGNS = [
  {n:'Capricorn',s:'♑',d:'Dec 22 – Jan 19',e:'Earth',p:'Saturn',t:'Ambitious, disciplined, patient, and pragmatic. Natural strategists who build lasting foundations.'},
  {n:'Aquarius',s:'♒',d:'Jan 20 – Feb 18',e:'Air',p:'Uranus',t:'Original, independent, and humanitarian. Big-picture thinkers drawn to innovation and ideas.'},
  {n:'Pisces',s:'♓',d:'Feb 19 – Mar 20',e:'Water',p:'Neptune',t:'Empathetic, artistic, and deeply intuitive. Imaginative souls with rich emotional depth.'},
  {n:'Aries',s:'♈',d:'Mar 21 – Apr 19',e:'Fire',p:'Mars',t:'Bold, pioneering, and energetic. Decisive starters who thrive on momentum and direct action.'},
  {n:'Taurus',s:'♉',d:'Apr 20 – May 20',e:'Earth',p:'Venus',t:'Grounded, loyal, and sensory-minded. Values consistency, craftsmanship, and calm stability.'},
  {n:'Gemini',s:'♊',d:'May 21 – Jun 20',e:'Air',p:'Mercury',t:'Curious, articulate, and adaptable. Quick learners who connect disparate ideas and people.'},
  {n:'Cancer',s:'♋',d:'Jun 21 – Jul 22',e:'Water',p:'Moon',t:'Protective, perceptive, and devoted. Creates warmth and deep loyalty in close circles.'},
  {n:'Leo',s:'♌',d:'Jul 23 – Aug 22',e:'Fire',p:'Sun',t:'Warm-hearted, expressive, and confident. Natural encouragers who bring creative energy.'},
  {n:'Virgo',s:'♍',d:'Aug 23 – Sep 22',e:'Earth',p:'Mercury',t:'Thoughtful, precise, and observant. Excels at refining systems and practical problem-solving.'},
  {n:'Libra',s:'♎',d:'Sep 23 – Oct 22',e:'Air',p:'Venus',t:'Diplomatic, fair-minded, and aesthetic. Seeks equilibrium, partnership, and grace.'},
  {n:'Scorpio',s:'♏',d:'Oct 23 – Nov 21',e:'Water',p:'Pluto',t:'Focused, resourceful, and fiercely loyal. Drawn to depth, truth, and transformation.'},
  {n:'Sagittarius',s:'♐',d:'Nov 22 – Dec 21',e:'Fire',p:'Jupiter',t:'Optimistic, philosophical, and adventurous. Thrives on exploration, humor, and broad horizons.'}
];
const CHINESE = ['Rat','Ox','Tiger','Rabbit','Dragon','Snake','Horse','Goat','Monkey','Rooster','Dog','Pig'];

function getSunSign(m, d){
  /* Cutoff day per month (1..12) where sign transitions on day > cutoff */
  const cutoffs = [0, 19, 18, 20, 19, 20, 20, 22, 22, 22, 22, 21, 21];
  /* If d <= cutoff[m], sign index is m-1 (Jan->0 Capricorn, Feb->1 Aquarius... Dec->11 Sagittarius); else m % 12 */
  return d <= cutoffs[m] ? SIGNS[m - 1] : SIGNS[m % 12];
}

/* The Chinese year starts at Lunar New Year (21 January to 20 February), not on 1 January */
function chineseYear(date){
  const y = date.getFullYear();
  try {
    const noon = new Date(y, date.getMonth(), date.getDate(), 12);
    const part = new Intl.DateTimeFormat('en-u-ca-chinese', {year:'numeric'}).formatToParts(noon).find(p => p.type === 'relatedYear');
    if(part && Math.abs(part.value - y) <= 1) return Number(part.value);
  } catch(e) {}
  return date.getMonth() === 0 || (date.getMonth() === 1 && date.getDate() < 4) ? y - 1 : y;
}

function calcZodiac(){
  const dob = parseLocalDate(document.getElementById('zod-dob').value);
  if(!dob){ showCalcError('Enter a valid date of birth.'); return; }
  showCalcError('');
  const m = dob.getMonth() + 1, d = dob.getDate(), y = dob.getFullYear();
  const hour = parseInt(document.getElementById('zod-hr').value, 10);
  const sun = getSunSign(m, d);
  /* Synodic/sidereal lunar approximation from J2000 epoch */
  const daysSinceJ2000 = (Date.UTC(y, m-1, d, hour>=0?hour:12) - Date.UTC(2000, 0, 1, 12)) / 86400000;
  const moonLon = ((218.316 + 13.176396 * daysSinceJ2000) % 360 + 360) % 360;
  const moonSignMap = [SIGNS[3],SIGNS[4],SIGNS[5],SIGNS[6],SIGNS[7],SIGNS[8],SIGNS[9],SIGNS[10],SIGNS[11],SIGNS[0],SIGNS[1],SIGNS[2]];
  const moon = moonSignMap[Math.floor(moonLon / 30)];
  const chinIdx = ((chineseYear(dob) - 1900) % 12 + 12) % 12;
  let lp = String(y).concat(String(m), String(d)).split('').reduce((a,b)=>a+Number(b), 0);
  while(lp > 9 && lp !== 11 && lp !== 22 && lp !== 33){ lp = String(lp).split('').reduce((a,b)=>a+Number(b),0); }
  document.getElementById('zod-main').textContent = `${sun.s} ${sun.n}`;
  document.getElementById('zod-sub').textContent = `${sun.d} · ${sun.e} Element`;
  document.getElementById('zod-sun').textContent = `${sun.s} ${sun.n}`;
  document.getElementById('zod-moon').textContent = hour >= 0 ? `${moon.s} ${moon.n} (approx)` : 'Select birth hour';
  document.getElementById('zod-chin').textContent = CHINESE[chinIdx];
  document.getElementById('zod-life').textContent = lp;
  document.getElementById('zod-elem').textContent = sun.e;
  document.getElementById('zod-plan').textContent = sun.p;
  document.getElementById('zod-traits').innerHTML = `<div style="font-family:var(--font-mono);font-size:10px;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;margin-bottom:.35rem">${sun.n} Profile</div><div style="font-size:13px;color:var(--ink2);line-height:1.6">${sun.t}</div>`;
  document.getElementById('zod-res').classList.add('on');
}

/* 23 & 24. INDIA SALARY & INCOME TAX (TAX YEAR 2026-27, 1 April 2026 to 31 March 2027; same rates as FY 2025-26) */
let salRegime = 'new';
function setSalRegime(r){
  salRegime = r;
  document.getElementById('sal-new').classList.toggle('on', r==='new');
  document.getElementById('sal-old').classList.toggle('on', r==='old');
  const dedWrap = document.getElementById('sal-ded-wrap');
  if(dedWrap) dedWrap.style.display = r==='old' ? '' : 'none';
  calcSalary();
}

/* Surcharge on high incomes, with marginal relief: going over a limit never costs more than the extra income. */
function indiaTax(taxable, baseTax, limits){
  const withSurcharge = (inc, rate) => baseTax(inc) * (1 + rate / 100);
  let total = baseTax(taxable);
  limits.forEach(([limit, rate], i) => {
    if(taxable <= limit) return;
    const atLimit = withSurcharge(limit, i ? limits[i - 1][1] : 0);
    total = Math.min(withSurcharge(taxable, rate), atLimit + taxable - limit);
  });
  return Math.round(total * 1.04); /* 4% Health & Education Cess */
}
function slabTax(income, slabs){
  let tax = 0, rem = income;
  for(const [band, rate] of slabs){
    const chunk = Math.min(rem, band);
    tax += chunk * rate;
    rem -= chunk;
    if(rem <= 0) break;
  }
  return tax;
}

function calcTaxNew(grossIncome){
  /* ₹75k standard deduction, ₹4L slab steps, no tax up to ₹12L taxable, with marginal relief just above it */
  const slabs = [[400000,0],[400000,0.05],[400000,0.10],[400000,0.15],[400000,0.20],[400000,0.25],[Infinity,0.30]];
  const base = inc => inc <= 1200000 ? 0 : Math.min(slabTax(inc, slabs), inc - 1200000);
  return indiaTax(Math.max(0, grossIncome - 75000), base, [[5e6,10],[1e7,15],[2e7,25]]);
}

function calcTaxOld(grossIncome, deductions){
  const slabs = [[250000,0],[250000,0.05],[500000,0.20],[Infinity,0.30]];
  const base = inc => inc <= 500000 ? 0 : slabTax(inc, slabs);
  return indiaTax(Math.max(0, grossIncome - 50000 - Math.max(0, deductions)), base, [[5e6,10],[1e7,15],[2e7,25],[5e7,37]]);
}

function calcSalary(){
  const g = parseFloat(document.getElementById('sal-gross').value);
  const pf = parseFloat(document.getElementById('sal-pf').value);
  const oldDed = parseFloat(document.getElementById('sal-ded') ? document.getElementById('sal-ded').value : 150000) || 0;
  if(!g || g <= 0){ showCalcError('Enter annual gross CTC / salary.'); return; }
  showCalcError('');
  const pfPct = isNaN(pf) ? 12 : pf;
  const pfAmt = Math.round(g * 0.5 * (pfPct / 100)); /* Basic assumed 50% of gross */
  const tx = salRegime === 'new' ? calcTaxNew(g) : calcTaxOld(g, oldDed);
  const annualTH = Math.max(0, g - tx - pfAmt);
  document.getElementById('sal-main').textContent = fmtMoney(Math.round(annualTH / 12), 0, true);
  document.getElementById('sal-ann').textContent = fmtMoney(Math.round(annualTH), 0, true);
  document.getElementById('sal-tax').textContent = fmtMoney(tx, 0, true);
  document.getElementById('sal-pfd').textContent = fmtMoney(pfAmt, 0, true);
  document.getElementById('sal-rate').textContent = ((tx / g) * 100).toFixed(1) + '%';
  document.getElementById('sal-res').classList.add('on');
}

function calcTax(){
  const inc = parseFloat(document.getElementById('itx-inc').value);
  const c80 = Math.min(parseFloat(document.getElementById('itx-80c').value)||0, 150000);
  const hra = parseFloat(document.getElementById('itx-hra').value) || 0;
  const oth = parseFloat(document.getElementById('itx-oth').value) || 0;
  if(!inc || inc <= 0){ showCalcError('Enter your annual gross income.'); return; }
  showCalcError('');
  const nt = calcTaxNew(inc), ot = calcTaxOld(inc, c80 + hra + oth);
  const better = nt <= ot ? 'New Regime' : 'Old Regime';
  const save = Math.abs(nt - ot);
  document.getElementById('itx-main').textContent = save === 0 ? 'Both Equal ('+fmtMoney(nt,0,true)+')' : `${better} wins`;
  document.getElementById('itx-winner').textContent = save === 0 ? 'Identical tax liability under both regimes' : `${better} saves you ${fmtMoney(save,0,true)} in FY 2026-27`;
  document.getElementById('itx-old').textContent = fmtMoney(ot, 0, true);
  document.getElementById('itx-new').textContent = fmtMoney(nt, 0, true);
  document.getElementById('itx-save').textContent = fmtMoney(save, 0, true);
  document.getElementById('itx-best').textContent = better;
  document.getElementById('itx-res').classList.add('on');
}

/* PAKISTAN INCOME TAX & SALARY. Tax year 2027 (1 July 2026 to 30 June 2027), Income Tax Ordinance 2001,
   First Schedule, Part I, Division I. Each row: [income above, rate %]. */
const PK_SLABS = {
  salaried: [[600000,1],[1200000,11],[2200000,20],[3200000,25],[4100000,29],[5600000,32],[7000000,35]],
  business: [[600000,15],[1200000,20],[1600000,30],[3200000,40],[5600000,45]],
  salaried2026: [[600000,1],[1200000,11],[2200000,23],[3200000,30],[4100000,35]]
};
/* Section 4AB surcharge, on the tax, when taxable income is above Rs 10 million. Salaried: 9% last year, none now. */
const PK_SURCHARGE = {salaried:0, business:10, salaried2026:9};

function pkTax(income, type){
  const slabs = PK_SLABS[type];
  let tax = 0, top = 0;
  slabs.forEach(([from, rate], i) => {
    if(income <= from) return;
    const to = i + 1 < slabs.length ? slabs[i + 1][0] : Infinity;
    tax += (Math.min(income, to) - from) * rate / 100;
    top = rate;
  });
  const surcharge = income > 10000000 ? tax * PK_SURCHARGE[type] / 100 : 0;
  return {total: Math.round(tax + surcharge), surcharge: Math.round(surcharge), top};
}

const fmtPKR = v => fmtMoney(Math.round(v), 0, 'PKR');
const pkChange = diff => diff > 0 ? fmtPKR(diff) + ' less' : diff < 0 ? fmtPKR(-diff) + ' more' : 'No change';

function calcPkTax(){
  const inc = parseFloat(document.getElementById('pkt-inc').value);
  const type = document.getElementById('pkt-type').value === 'business' ? 'business' : 'salaried';
  if(!inc || inc <= 0){ showCalcError('Enter your taxable income for the year.'); return; }
  showCalcError('');
  const t = pkTax(inc, type);
  const last = type === 'salaried' ? pkTax(inc, 'salaried2026').total : t.total;   /* business rates did not change */
  document.getElementById('pkt-main').textContent = fmtPKR(t.total);
  document.getElementById('pkt-mon').textContent = fmtPKR(t.total / 12);
  document.getElementById('pkt-rate').textContent = (t.total / inc * 100).toFixed(1) + '%';
  document.getElementById('pkt-top').textContent = t.top + '%';
  document.getElementById('pkt-sur').textContent = fmtPKR(t.surcharge);
  document.getElementById('pkt-diff').textContent = pkChange(last - t.total);
  document.getElementById('pkt-left').textContent = fmtPKR(inc - t.total);
  document.getElementById('pkt-res').classList.add('on');
}

function calcPkSalary(){
  const num = id => Math.max(0, parseFloat(document.getElementById(id).value) || 0);
  const gross = num('pks-gross'), eobi = num('pks-eobi'), other = num('pks-other');
  if(!gross){ showCalcError('Enter your gross monthly salary.'); return; }
  showCalcError('');
  /* The user enters only the exempt part (at most 10% of basic pay). Safety cap: basic + allowance can't exceed gross, so never more than gross / 11. */
  const medical = Math.min(num('pks-med'), gross / 11);
  const taxable = Math.round((gross - medical) * 12);
  const tax = pkTax(taxable, 'salaried').total;
  const home = gross - tax / 12 - eobi - other;
  document.getElementById('pks-main').textContent = fmtPKR(home);
  document.getElementById('pks-tax').textContent = fmtPKR(tax / 12);
  document.getElementById('pks-year').textContent = fmtPKR(tax);
  document.getElementById('pks-taxable').textContent = fmtPKR(taxable);
  document.getElementById('pks-rate').textContent = (tax / (gross * 12) * 100).toFixed(1) + '%';
  document.getElementById('pks-home').textContent = fmtPKR(home * 12);
  document.getElementById('pks-diff').textContent = pkChange((pkTax(taxable, 'salaried2026').total - tax) / 12);
  document.getElementById('pks-res').classList.add('on');
}

/* 25. PREGNANCY */
let pregMode = 'lmp';
function setPregMode(m){
  pregMode = m;
  document.getElementById('preg-lmp').classList.toggle('on', m==='lmp');
  document.getElementById('preg-con').classList.toggle('on', m==='con');
  document.getElementById('preg-lbl').textContent = m==='lmp' ? 'First day of last period (LMP)' : 'Estimated conception date';
  calcPreg();
}
function calcPreg(){
  const d = parseLocalDate(document.getElementById('preg-date').value);
  if(!d){ showCalcError('Select a valid date.'); return; }
  showCalcError('');
  const lmp = pregMode==='lmp' ? d : new Date(d.getFullYear(), d.getMonth(), d.getDate() - 14);
  const due = new Date(lmp.getFullYear(), lmp.getMonth(), lmp.getDate() + 280);
  const con = new Date(lmp.getFullYear(), lmp.getMonth(), lmp.getDate() + 14);
  const now = new Date();
  const wk = Math.floor((now - lmp) / 86400000 / 7);
  const dl = Math.max(0, Math.ceil((due - now) / 86400000));
  const tri = wk <= 12 ? '1st Trimester' : wk <= 27 ? '2nd Trimester' : '3rd Trimester';
  const fmt = x => x.toLocaleDateString('en-US',{month:'long',day:'numeric',year:'numeric'});
  document.getElementById('preg-main').textContent = fmt(due);
  document.getElementById('preg-wk').textContent = (wk >= 1 && wk <= 42) ? `Week ${wk}` : '—';
  document.getElementById('preg-tri').textContent = (wk >= 1 && wk <= 42) ? tri : '—';
  document.getElementById('preg-days').textContent = dl + ' days';
  document.getElementById('preg-con2').textContent = fmt(con);
  const milestones = [{w:6,t:'Early fetal heartbeat'},{w:12,t:'NT scan & end of 1st trimester'},{w:20,t:'Mid-pregnancy anatomy scan'},{w:28,t:'3rd trimester begins'},{w:37,t:'Early term milestone'},{w:40,t:'Estimated due date'}];
  const upcoming = milestones.filter(x => x.w >= Math.max(1, wk)).slice(0, 4);
  document.getElementById('preg-ms').innerHTML = '<div style="font-family:var(--font-mono);font-size:10px;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;margin-bottom:.4rem">Key Milestones</div>' +
    upcoming.map(x=>{
      const md = new Date(lmp.getFullYear(), lmp.getMonth(), lmp.getDate() + x.w*7);
      return `<div style="display:flex;justify-content:space-between;font-size:12.5px;padding:4px 0;border-bottom:1px solid var(--border)"><span style="color:var(--ink2)">${x.t}</span><span style="font-family:var(--font-mono);font-size:11px;color:var(--ink3)">Wk ${x.w} (${md.toLocaleDateString('en-US',{month:'short',day:'numeric'})})</span></div>`;
    }).join('');
  document.getElementById('preg-res').classList.add('on');
}

/* 26. MORTGAGE */
function calcMortgage(){
  const price = parseFloat(document.getElementById('mort-price').value) || 0;
  const down = parseFloat(document.getElementById('mort-down').value) || 0;
  const p = price - down;
  const annualR = parseFloat(document.getElementById('mort-rate').value);
  const yrs = parseFloat(document.getElementById('mort-yrs').value);
  if(p <= 0 || isNaN(annualR) || annualR < 0 || !yrs || yrs <= 0){ showCalcError('Ensure home price exceeds down payment and rate/tenure are positive.'); return; }
  showCalcError('');
  const r = annualR / 12 / 100, n = yrs * 12;
  const emi = r === 0 ? p / n : p * (r * Math.pow(1+r, n)) / (Math.pow(1+r, n) - 1);
  const tot = emi * n, int = tot - p;
  document.getElementById('mort-main').textContent = fmtMoney(Math.round(emi));
  document.getElementById('mort-loan').textContent = fmtMoney(Math.round(p));
  document.getElementById('mort-int').textContent = fmtMoney(Math.round(int));
  document.getElementById('mort-tot').textContent = fmtMoney(Math.round(tot));
  document.getElementById('mort-pct').textContent = ((int / tot) * 100).toFixed(1) + '%';
  document.getElementById('mort-res').classList.add('on');
}

/* 27. MACRO */
function calcMacro(){
  const goal = document.getElementById('mac-goal').value;
  const w = parseFloat(document.getElementById('mac-wt').value);
  const base = parseFloat(document.getElementById('mac-cals').value);
  if(!w || w <= 0 || !base || base < 1000){ showCalcError('Enter body weight and maintenance calories (1000+).'); return; }
  showCalcError('');
  const cals = goal==='cut' ? Math.min(base, Math.max(1200, base - 500)) : goal==='bulk' ? base + 300 : base;
  const pG = goal==='cut' ? w * 2.2 : goal==='bulk' ? w * 1.9 : w * 1.6;
  const fG = (cals * 0.27) / 9;
  const cG = Math.max(30, (cals - pG*4 - fG*9) / 4);
  const totalKcal = pG*4 + cG*4 + fG*9;
  const pP = Math.round((pG*4 / totalKcal) * 100), fP = Math.round((fG*9 / totalKcal) * 100), cP = Math.max(0, 100 - pP - fP);
  document.getElementById('mac-main').textContent = Math.round(totalKcal).toLocaleString() + ' kcal';
  document.getElementById('mac-sub').textContent = goal==='cut' ? 'Fat-loss deficit target' : goal==='bulk' ? 'Lean muscle surplus target' : 'Daily maintenance split';
  document.getElementById('mac-pro').textContent = Math.round(pG) + ' g';
  document.getElementById('mac-carb').textContent = Math.round(cG) + ' g';
  document.getElementById('mac-fat').textContent = Math.round(fG) + ' g';
  document.getElementById('mac-pkg').textContent = (pG / w).toFixed(1) + ' g/kg';
  document.getElementById('mac-pb').style.width = pP + '%';
  document.getElementById('mac-cb').style.width = cP + '%';
  document.getElementById('mac-fb').style.width = fP + '%';
  document.getElementById('mac-res').classList.add('on');
}

/* 28. NET WORTH */
function nwRowHTML(type, label, val=''){
  return `<div style="display:flex;gap:6px;margin-bottom:6px">
    <input type="text" value="${label}" placeholder="${type==='a'?'Asset':'Liability'}" aria-label="${type==='a'?'Asset name':'Liability name'}" style="flex:1.4;padding:8px 10px;font-size:13px">
    <input type="number" value="${val}" placeholder="Amount" aria-label="Amount" class="nw-${type}-val" style="flex:1;padding:8px 10px;font-size:13px">
  </div>`;
}
function initNWRows(){
  const al = document.getElementById('nw-a-list'), ll = document.getElementById('nw-l-list');
  if(!al || !ll || al.children.length > 0) return;
  const mult = (CURRENCIES[activeCur]||{}).mult || 1;
  al.innerHTML = nwRowHTML('a','Cash & Savings', Math.round(15000*mult)) + nwRowHTML('a','Investments / Retirement', Math.round(65000*mult)) + nwRowHTML('a','Real Estate / Vehicle', Math.round(220000*mult));
  ll.innerHTML = nwRowHTML('l','Mortgage / Home Loan', Math.round(140000*mult)) + nwRowHTML('l','Auto / Student Loan', Math.round(12000*mult)) + nwRowHTML('l','Credit Card Balance', Math.round(1500*mult));
}
function addNWRow(t){
  const c = document.getElementById('nw-'+t+'-list');
  if(c){ const d = document.createElement('div'); d.innerHTML = nwRowHTML(t, '', ''); c.appendChild(d.firstChild); }
}
function calcNetWorth(){
  const a = [...document.querySelectorAll('.nw-a-val')].reduce((s,i)=>s+(parseFloat(i.value)||0), 0);
  const l = [...document.querySelectorAll('.nw-l-val')].reduce((s,i)=>s+(parseFloat(i.value)||0), 0);
  const nw = a - l;
  document.getElementById('nw-main').textContent = fmtMoney(Math.round(nw));
  document.getElementById('nw-sub').textContent = nw >= 0 ? 'You own more than you owe' : 'You owe more than you own';
  document.getElementById('nw-assets').textContent = fmtMoney(Math.round(a));
  document.getElementById('nw-liab').textContent = fmtMoney(Math.round(l));
  document.getElementById('nw-ratio').textContent = a > 0 ? ((l / a) * 100).toFixed(1) + '%' : '—';
  document.getElementById('nw-status').textContent = a <= 0 ? '—' : l/a < 0.35 ? 'Low debt' : l/a <= 0.6 ? 'Moderate debt' : 'High debt';
  document.getElementById('nw-res').classList.add('on');
}

/* 29. NUMBER TO WORDS */
let n2wFmt = 'indian';
function setN2WFmt(f){
  n2wFmt = f;
  document.getElementById('n2w-ind').classList.toggle('on', f==='indian');
  document.getElementById('n2w-int').classList.toggle('on', f==='intl');
  liveN2W();
}
function liveN2W(){
  const inp = document.getElementById('n2w-num');
  const mEl = document.getElementById('n2w-main'), cEl = document.getElementById('n2w-cheque');
  if(!inp || !mEl) return;
  const n = parseFloat(inp.value);
  if(isNaN(n) || n < 0 || n > 999999999999){ mEl.textContent = 'Enter a non-negative number (up to 999 billion)'; if(cEl) cEl.textContent = ''; return; }
  const ones=['','one','two','three','four','five','six','seven','eight','nine','ten','eleven','twelve','thirteen','fourteen','fifteen','sixteen','seventeen','eighteen','nineteen'];
  const tens=['','','twenty','thirty','forty','fifty','sixty','seventy','eighty','ninety'];
  const h3 = x => x===0 ? '' : x<20 ? ones[x] : x<100 ? tens[Math.floor(x/10)]+(x%10?'-'+ones[x%10]:'') : ones[Math.floor(x/100)]+' hundred'+(x%100?' and '+h3(x%100):'');
  const places = n2wFmt === 'indian' ? [[1e7,'crore'],[1e5,'lakh'],[1e3,'thousand']] : [[1e9,'billion'],[1e6,'million'],[1e3,'thousand']];
  const words = x => {
    const p = [];
    for(const [size, name] of places) if(x >= size){ p.push(words(Math.floor(x/size)) + ' ' + name); x %= size; }
    if(x) p.push(h3(x));
    return p.join(' ');
  };
  const hundredths = Math.round(n * 100), ni = Math.floor(hundredths / 100), part = hundredths % 100;
  const whole = words(ni) || 'zero';
  const w = whole + (part ? ' point ' + String(part).padStart(2,'0').replace(/0$/,'').split('').map(c => c==='0' ? 'zero' : ones[c]).join(' ') : '');
  const cap = w.charAt(0).toUpperCase() + w.slice(1);
  mEl.textContent = cap;
  if(cEl) cEl.textContent = `Cheque format: "${whole.charAt(0).toUpperCase() + whole.slice(1)} ${n2wFmt==='indian'?'Rupees':'Dollars'}${part ? ' and ' + h3(part) + (n2wFmt==='indian'?' Paise':' Cents') : ''} Only"`;
}

/* 30. RUNNING PACE */
let paceMode = 'time';
function setPaceMode(m){
  paceMode = m;
  document.getElementById('pace-mt').classList.toggle('on', m==='time');
  document.getElementById('pace-mp').classList.toggle('on', m==='pace');
  document.getElementById('pace-time-f').style.display = m==='time' ? '' : 'none';
  document.getElementById('pace-pace-f').style.display = m==='pace' ? '' : 'none';
  calcPace();
}
function calcPace(){
  const ds = document.getElementById('pace-dist').value;
  const dist = ds==='custom' ? parseFloat(document.getElementById('pace-cust').value) : parseFloat(ds);
  if(!dist || dist <= 0){ showCalcError('Enter a positive race distance.'); return; }
  let sec;
  if(paceMode === 'time'){
    const h=parseFloat(document.getElementById('pace-h').value)||0, m=parseFloat(document.getElementById('pace-m').value)||0, s=parseFloat(document.getElementById('pace-s').value)||0;
    sec = h*3600 + m*60 + s;
  } else {
    const pm=parseFloat(document.getElementById('pace-pm').value)||0, ps=parseFloat(document.getElementById('pace-ps').value)||0;
    sec = (pm*60 + ps) * dist;
  }
  if(!sec || sec <= 0){ showCalcError('Enter a valid finish time or target pace.'); return; }
  showCalcError('');
  const pkm = sec / dist, spd = dist / (sec / 3600), pmi = pkm * 1.609344;
  const ft = t => { const s = Math.round(t); return `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`; };
  const ftt = t => { const s = Math.round(t); return `${Math.floor(s/3600)}h ${Math.floor((s%3600)/60)}m ${s%60}s`; };
  document.getElementById('pace-main').textContent = ft(pkm) + ' /km';
  document.getElementById('pace-sub').textContent = `${ftt(sec)} total for ${dist} km`;
  document.getElementById('pace-pkm').textContent = ft(pkm) + ' min/km';
  document.getElementById('pace-spd').textContent = spd.toFixed(2) + ' km/h';
  document.getElementById('pace-fin').textContent = ftt(sec);
  document.getElementById('pace-pmi').textContent = ft(pmi) + ' min/mi';
  document.getElementById('pace-res').classList.add('on');
}

/* 31. DEBT PAYOFF */
function debtRowHTML(label, bal, rate, min){
  return `<div class="debt-row" style="display:grid;grid-template-columns:1.8fr 1.1fr .9fr 1fr;gap:6px;margin-bottom:6px">
    <input type="text" value="${label}" placeholder="Debt name" aria-label="Debt name" style="padding:8px;font-size:12.5px">
    <input type="number" value="${bal}" placeholder="Balance" aria-label="Balance" class="debt-bal" style="padding:8px;font-size:12.5px">
    <input type="number" value="${rate}" step="0.1" placeholder="APR %" aria-label="Interest rate" class="debt-rate" style="padding:8px;font-size:12.5px">
    <input type="number" value="${min}" placeholder="Min/mo" aria-label="Minimum payment" class="debt-min" style="padding:8px;font-size:12.5px">
  </div>`;
}
function initDebtRows(){
  const el = document.getElementById('debt-rows');
  if(!el || el.children.length > 0) return;
  const m = (CURRENCIES[activeCur]||{}).mult || 1;
  el.innerHTML = debtRowHTML('Credit Card', Math.round(3500*m), 24, Math.round(120*m)) + debtRowHTML('Personal Loan', Math.round(12000*m), 13.5, Math.round(350*m)) + debtRowHTML('Auto Loan', Math.round(18000*m), 8.5, Math.round(420*m));
}
function addDebtRow(){
  const el = document.getElementById('debt-rows');
  if(el){ const d=document.createElement('div'); d.innerHTML=debtRowHTML('','','',''); el.appendChild(d.firstChild); }
}
function runDebtSim(debts, extra, sortFn){
  let ds = debts.map(d=>({...d})).sort(sortFn);
  /* The same total goes out every month, so a cleared debt's payment rolls over to the next debt */
  const budget = extra + ds.reduce((sum, d) => sum + d.min, 0);
  let totInt = 0, mo = 0;
  while(ds.some(d=>d.bal > 0.01) && mo < 600){
    mo++;
    let pool = budget;
    ds.forEach(d => { const int = d.bal * (d.rate/12/100); totInt += int; d.bal += int; });
    ds.forEach(d => { const pay = Math.min(d.bal, d.min); d.bal -= pay; pool -= pay; });
    ds.forEach(d => { const pay = Math.min(d.bal, pool); d.bal -= pay; pool -= pay; });
  }
  return {months:mo, totalInt:totInt};
}
function calcDebt(){
  const debts = [];
  document.querySelectorAll('.debt-row').forEach(r => {
    const bal = parseFloat(r.querySelector('.debt-bal').value)||0;
    const rate = parseFloat(r.querySelector('.debt-rate').value)||0;
    const min = parseFloat(r.querySelector('.debt-min').value)||0;
    if(bal > 0) debts.push({bal, rate, min});
  });
  if(!debts.length){ showCalcError('Enter at least one debt with a balance.'); return; }
  showCalcError('');
  const extra = parseFloat(document.getElementById('debt-extra').value) || 0;
  const av = runDebtSim(debts, extra, (a,b)=>b.rate - a.rate);
  const sb = runDebtSim(debts, extra, (a,b)=>a.bal - b.bal);
  document.getElementById('debt-av-m').textContent = av.months >= 600 ? '50+ yrs (raise payment)' : `${av.months} mos (${(av.months/12).toFixed(1)} yrs)`;
  document.getElementById('debt-av-i').textContent = fmtMoney(Math.round(av.totalInt));
  document.getElementById('debt-sb-m').textContent = sb.months >= 600 ? '50+ yrs' : `${sb.months} mos (${(sb.months/12).toFixed(1)} yrs)`;
  document.getElementById('debt-sb-i').textContent = fmtMoney(Math.round(sb.totalInt));
  const diff = Math.round(sb.totalInt - av.totalInt);
  const head = t => `<div style="font-size:13.5px;font-weight:700;color:var(--ink);margin-bottom:3px">${t}</div>`, note = t => `<div style="font-size:12.5px;color:var(--ink2)">${t}</div>`;
  document.getElementById('debt-winner').innerHTML = diff > 0
    ? head(`Avalanche saves ${fmtMoney(diff)} in interest`) + note('Paying the highest rate first costs least. Snowball clears a small debt sooner, if that helps you keep going.')
    : diff < 0
    ? head(`Snowball saves ${fmtMoney(-diff)} in interest`) + note('With these minimums, paying the smallest balance first happens to cost less.')
    : head(`Both cost the same: ${fmtMoney(Math.round(av.totalInt))} in interest`) + note('Here both methods pay the debts in the same order.');
  document.getElementById('debt-res').classList.add('on');
}

/* ── PAGE INITIALIZER FOR CALCULATOR PAGES ── */
const CALC_RUNNERS = {
  age:calcAge, bmi:calcBMI, emi:calcEMI, gpa:calcGPA, tip:calcTip, love:calcLove,
  percent:calcPct, discount:calcDiscount, calorie:calcCalorie, compound:calcCompound,
  sip:calcSIP, sleep:calcSleep, ideal:calcIdeal, water:calcWater, date:calcDate,
  cgpa:calcCGPA, roi:calcROI, currency:liveCur, unit:convertUnits, lucky:calcLucky,
  wyr:calcWYR, zodiac:calcZodiac, salary:calcSalary, tax:calcTax, pregnancy:calcPreg,
  mortgage:calcMortgage, macro:calcMacro, networth:calcNetWorth, num2words:liveN2W,
  pace:calcPace, debt:calcDebt, 'pakistan-salary':calcPkSalary, 'pakistan-income-tax':calcPkTax
};

function setSensibleDefaults(id){
  const c = CURRENCIES[activeCur] || CURRENCIES.INR;
  const setIfEmpty = (eid, val) => { const el=document.getElementById(eid); if(el && !el.value) el.value = val; };
  if(id==='emi'){ document.getElementById('emi-p').value = c.emiP; setIfEmpty('emi-r','8.5'); setIfEmpty('emi-n','5'); }
  else if(id==='sip'){ document.getElementById('sip-a').value = c.sipA; }
  else if(id==='mortgage'){ document.getElementById('mort-price').value = c.mortP; document.getElementById('mort-down').value = c.mortD; setIfEmpty('mort-rate','8.5'); setIfEmpty('mort-yrs','20'); }
  else if(id==='compound'){ document.getElementById('ci-p').value = c.ciP; setIfEmpty('ci-r','10'); setIfEmpty('ci-t','10'); }
  else if(id==='roi'){ document.getElementById('roi-c').value = c.roiC; document.getElementById('roi-r').value = c.roiR; setIfEmpty('roi-t','3'); }
  else if(id==='debt'){ document.getElementById('debt-extra').value = c.debtEx; }
  else if(id==='tip'){ document.getElementById('tip-bill').value = c.tipB; }
  else if(id==='discount'){ document.getElementById('disc-price').value = c.discP; setIfEmpty('disc-pct','20'); }
  else if(id==='age'){ setIfEmpty('dob','1995-06-15'); document.getElementById('calcDate').value = todayISO(); }
  else if(id==='date'){
    setIfEmpty('dt-start', todayISO());
    const plus30 = new Date(Date.now() + 30*86400000);
    setIfEmpty('dt-end', plus30.getFullYear()+'-'+String(plus30.getMonth()+1).padStart(2,'0')+'-'+String(plus30.getDate()).padStart(2,'0'));
    setIfEmpty('dt-base', todayISO()); setIfEmpty('dt-add-val','45');
  }
  else if(id==='pregnancy'){
    const minus8w = new Date(Date.now() - 56*86400000);
    setIfEmpty('preg-date', minus8w.getFullYear()+'-'+String(minus8w.getMonth()+1).padStart(2,'0')+'-'+String(minus8w.getDate()).padStart(2,'0'));
  }
  else if(id==='zodiac'){ setIfEmpty('zod-dob','1996-08-04'); }
  else if(id==='lucky'){ setIfEmpty('lk-name','Alex Rivera'); setIfEmpty('lk-dob','1994-11-18'); }
}

function runInitialCalc(id, allowURLOverride=true){
  document.querySelectorAll('.cur-sym').forEach(el => el.textContent = (CURRENCIES[activeCur]||CURRENCIES.INR).sym);
  if(id==='gpa') initGPARows();
  else if(id==='networth'){ const al=document.getElementById('nw-a-list'); if(al) al.innerHTML=''; initNWRows(); }
  else if(id==='debt'){ const dl=document.getElementById('debt-rows'); if(dl) dl.innerHTML=''; initDebtRows(); }
  else if(id==='unit') renderUnitFields();
  else if(id==='percent') renderPctMode();
  else if(id==='currency') initCur();
  else if(id==='wyr') initWYR();

  setSensibleDefaults(id);
  if(allowURLOverride) applyURLParams();
  if(CALC_RUNNERS[id]) CALC_RUNNERS[id]();
}

/* ── BOOT ── */
(function boot(){
  initTheme();
  initStreak();
  const curSel = document.getElementById('global-cur');
  if(curSel){
    Object.keys(MORE_CURRENCIES).sort().forEach(c => curSel.add(new Option(`${CURRENCIES[c].sym.trim() === c ? '' : CURRENCIES[c].sym.trim() + ' '}${c}`, c)));
    curSel.value = activeCur;
  }

  const pageCalcId = document.body.dataset.calcId;
  if(pageCalcId){
    const calc = CALCS.find(c=>c.id===pageCalcId);
    if(calc){ bumpFreq(pageCalcId); addHistory(pageCalcId, calc.title); }
    renderPers();
    runInitialCalc(pageCalcId, true);
    /* Bind Enter key inside calculator widget */
    const widget = document.getElementById('calc-widget');
    if(widget){
      widget.addEventListener('keydown', e => {
        if(e.key === 'Enter' && e.target.tagName !== 'BUTTON'){
          e.preventDefault();
          if(CALC_RUNNERS[pageCalcId]) CALC_RUNNERS[pageCalcId]();
        }
      });
    }
  } else if(document.getElementById('calc-grid')){
    isCompact = LS.get('ch-compact', false);
    if(isCompact){
      const b = document.getElementById('compact-btn');
      if(b){ b.textContent = '⊞ Expanded'; b.classList.add('on'); }
    }
    updateTabCounts();
    const tabBar = document.getElementById('tab-bar');
    if(tabBar){
      tabBar.addEventListener('click', e => {
        const btn = e.target.closest('.cat-tab');
        if(btn) switchTab(btn.dataset.cat);
      });
    }
    const initCat = new URLSearchParams(window.location.search).get('cat') || 'all';
    renderGrid(['all','finance','health','student','fun','utility'].includes(initCat) ? initCat : 'all');
    renderPers();
    initDaily();
    const hc = document.getElementById('hero-count');
    if(hc) hc.textContent = CALCS.length;
    const ha = document.getElementById('hero-age');
    if(ha) ha.textContent = (new Date().getFullYear() - 1995) + ' yrs';
  } else {
    renderPers();
  }
})();
