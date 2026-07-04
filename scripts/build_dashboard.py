#!/usr/bin/env python3
"""Generate SMIC stock dashboard HTML with embedded data."""

import json
from datetime import datetime

DATA_DIR = "/Users/yingzhou/Desktop/ai_for_finance/data"
OUTPUT = "/Users/yingzhou/Desktop/ai_for_finance/smic_dashboard.html"

# Load data
with open(f"{DATA_DIR}/smic_a_share.json", "r", encoding="utf-8") as f:
    a_data = json.load(f)

with open(f"{DATA_DIR}/smic_h_share.json", "r", encoding="utf-8") as f:
    h_data = json.load(f)

# Sort by date ascending
a_data.sort(key=lambda x: x["trade_date"])
h_data.sort(key=lambda x: x["trade_date"])

# Prepare chart data
a_dates = [d["trade_date"] for d in a_data]
a_closes = [d["close"] for d in a_data]
a_vols = [d["vol"] for d in a_data]
a_opens = [d["open"] for d in a_data]
a_highs = [d["high"] for d in a_data]
a_lows = [d["low"] for d in a_data]
a_amounts = [d["amount"] for d in a_data]
a_pct = [d.get("pct_chg", 0) for d in a_data]

h_dates = [d["trade_date"] for d in h_data]
h_closes = [d["close"] for d in h_data]
h_vols = [d["vol"] for d in h_data]
h_opens = [d["open"] for d in h_data]
h_highs = [d["high"] for d in h_data]
h_lows = [d["low"] for d in h_data]
h_amounts = [d["amount"] for d in h_data]
h_pct = [d.get("pct_chg", 0) for d in h_data]

# Key metrics for A-share
a_latest = a_data[-1]
a_first = a_data[0]
a_year_high = max(d["high"] for d in a_data)
a_year_low = min(d["low"] for d in a_data)
a_year_change = ((a_latest["close"] - a_first["close"]) / a_first["close"]) * 100
a_avg_vol = sum(a_vols) / len(a_vols)
a_max_vol_date = a_dates[a_vols.index(max(a_vols))]
a_max_vol = max(a_vols)

# Key metrics for H-share
h_latest = h_data[-1]
h_first = h_data[0]
h_year_high = max(d["high"] for d in h_data)
h_year_low = min(d["low"] for d in h_data)
h_year_change = ((h_latest["close"] - h_first["close"]) / h_first["close"]) * 100
h_avg_vol = sum(h_vols) / len(h_vols)
h_max_vol_date = h_dates[h_vols.index(max(h_vols))]
h_max_vol = max(h_vols)

# Format date labels
def fmt_date(d):
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}"

a_dates_fmt = [fmt_date(d) for d in a_dates]
h_dates_fmt = [fmt_date(d) for d in h_dates]

data_json = json.dumps({
    "a": {
        "dates": a_dates_fmt,
        "open": a_opens, "high": a_highs, "low": a_lows, "close": a_closes,
        "vol": a_vols, "amount": a_amounts, "pct": a_pct,
    },
    "h": {
        "dates": h_dates_fmt,
        "open": h_opens, "high": h_highs, "low": h_lows, "close": h_closes,
        "vol": h_vols, "amount": h_amounts, "pct": h_pct,
    }
}, ensure_ascii=False)

html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>中芯国际 · 股价交易看板</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5.5.0/dist/echarts.min.js"></script>
<style>
  :root {{
    --bg: #f5f6fa;
    --card: #ffffff;
    --text: #1a1a2e;
    --sub: #6b7280;
    --red: #ef4444;
    --green: #10b981;
    --blue: #3b82f6;
    --orange: #f59e0b;
    --border: #e5e7eb;
    --shadow: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04);
  }}
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif;
    background: var(--bg);
    color: var(--text);
    padding: 20px;
    min-height: 100vh;
  }}
  .header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
    flex-wrap: wrap;
    gap: 12px;
  }}
  .header h1 {{
    font-size: 24px;
    font-weight: 700;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .header h1 .badge {{
    font-size: 12px;
    background: linear-gradient(135deg, #667eea, #764ba2);
    color: #fff;
    padding: 3px 10px;
    border-radius: 20px;
    font-weight: 500;
  }}
  .header .date {{
    font-size: 13px;
    color: var(--sub);
  }}
  .tabs {{
    display: flex;
    gap: 8px;
    margin-bottom: 20px;
  }}
  .tab {{
    padding: 8px 20px;
    border-radius: 8px;
    font-size: 14px;
    font-weight: 600;
    cursor: pointer;
    border: 2px solid var(--border);
    background: var(--card);
    transition: all 0.2s;
    user-select: none;
  }}
  .tab.active {{
    border-color: var(--blue);
    color: var(--blue);
    background: #eff6ff;
  }}
  .tab:hover:not(.active) {{
    border-color: #cbd5e1;
  }}
  .metrics-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
    gap: 12px;
    margin-bottom: 20px;
  }}
  .metric {{
    background: var(--card);
    border-radius: 12px;
    padding: 16px;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
  }}
  .metric .label {{
    font-size: 12px;
    color: var(--sub);
    margin-bottom: 6px;
  }}
  .metric .value {{
    font-size: 22px;
    font-weight: 700;
    line-height: 1.2;
  }}
  .metric .sub {{
    font-size: 11px;
    margin-top: 4px;
  }}
  .up {{ color: var(--red); }}
  .down {{ color: var(--green); }}
  .charts-grid {{
    display: grid;
    grid-template-columns: 1fr;
    gap: 16px;
    margin-bottom: 16px;
  }}
  .chart-card {{
    background: var(--card);
    border-radius: 12px;
    padding: 20px;
    box-shadow: var(--shadow);
    border: 1px solid var(--border);
  }}
  .chart-card h3 {{
    font-size: 15px;
    font-weight: 600;
    margin-bottom: 12px;
    display: flex;
    align-items: center;
    gap: 8px;
  }}
  .chart-card h3 .tag {{
    font-size: 11px;
    padding: 2px 8px;
    border-radius: 4px;
    font-weight: 500;
  }}
  .tag-a {{ background: #fef3c7; color: #92400e; }}
  .tag-h {{ background: #dbeafe; color: #1e40af; }}
  .chart {{
    width: 100%;
    height: 380px;
  }}
  .chart-sm {{
    width: 100%;
    height: 280px;
  }}
  .two-col {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }}
  @media (max-width: 900px) {{
    .two-col {{ grid-template-columns: 1fr; }}
  }}
  .footer {{
    text-align: center;
    color: var(--sub);
    font-size: 12px;
    margin-top: 20px;
    padding-top: 16px;
    border-top: 1px solid var(--border);
  }}
</style>
</head>
<body>

<div class="header">
  <h1>中芯国际 股价交易看板 <span class="badge">SMIC</span></h1>
  <div class="date">数据区间：{a_dates_fmt[0]} ~ {a_dates_fmt[-1]} | 更新时间：{datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
</div>

<div class="tabs">
  <div class="tab active" data-market="a">A股 · 688981.SH</div>
  <div class="tab" data-market="h">港股 · 00981.HK</div>
  <div class="tab" data-market="both">AH 对比</div>
</div>

<!-- A-share metrics -->
<div id="metrics-a" class="metrics-grid">
  <div class="metric">
    <div class="label">最新收盘价</div>
    <div class="value">¥{a_latest["close"]:.2f}</div>
    <div class="sub {'up' if a_latest.get('pct_chg',0) >= 0 else 'down'}">{'↑' if a_latest.get('pct_chg',0) >= 0 else '↓'} {abs(a_latest.get('pct_chg',0)):.2f}%</div>
  </div>
  <div class="metric">
    <div class="label">年度涨跌幅</div>
    <div class="value {'up' if a_year_change >= 0 else 'down'}">{a_year_change:+.2f}%</div>
    <div class="sub">起价 ¥{a_first["close"]:.2f} → 今价 ¥{a_latest["close"]:.2f}</div>
  </div>
  <div class="metric">
    <div class="label">年内最高</div>
    <div class="value" style="color:var(--red)">¥{a_year_high:.2f}</div>
    <div class="sub">最高价</div>
  </div>
  <div class="metric">
    <div class="label">年内最低</div>
    <div class="value" style="color:var(--green)">¥{a_year_low:.2f}</div>
    <div class="sub">最低价</div>
  </div>
  <div class="metric">
    <div class="label">日均成交量</div>
    <div class="value">{a_avg_vol/10000:.1f}<span style="font-size:13px;color:var(--sub)"> 万手</span></div>
    <div class="sub">单日最大：{a_max_vol/10000:.1f} 万手 ({fmt_date(a_max_vol_date)})</div>
  </div>
  <div class="metric">
    <div class="label">最新成交额</div>
    <div class="value">{a_latest["amount"]/10000:.1f}<span style="font-size:13px;color:var(--sub)"> 万元</span></div>
    <div class="sub">最近交易日</div>
  </div>
</div>

<!-- H-share metrics (hidden initially) -->
<div id="metrics-h" class="metrics-grid" style="display:none">
  <div class="metric">
    <div class="label">最新收盘价</div>
    <div class="value">HK${h_latest["close"]:.2f}</div>
    <div class="sub {'up' if h_latest.get('pct_chg',0) >= 0 else 'down'}">{'↑' if h_latest.get('pct_chg',0) >= 0 else '↓'} {abs(h_latest.get('pct_chg',0)):.2f}%</div>
  </div>
  <div class="metric">
    <div class="label">年度涨跌幅</div>
    <div class="value {'up' if h_year_change >= 0 else 'down'}">{h_year_change:+.2f}%</div>
    <div class="sub">起价 HK${h_first["close"]:.2f} → 今价 HK${h_latest["close"]:.2f}</div>
  </div>
  <div class="metric">
    <div class="label">年内最高</div>
    <div class="value" style="color:var(--red)">HK${h_year_high:.2f}</div>
    <div class="sub">最高价</div>
  </div>
  <div class="metric">
    <div class="label">年内最低</div>
    <div class="value" style="color:var(--green)">HK${h_year_low:.2f}</div>
    <div class="sub">最低价</div>
  </div>
  <div class="metric">
    <div class="label">日均成交量</div>
    <div class="value">{h_avg_vol/10000:.0f}<span style="font-size:13px;color:var(--sub)"> 万股</span></div>
    <div class="sub">单日最大：{h_max_vol/10000000:.1f} 千万 ({fmt_date(h_max_vol_date)})</div>
  </div>
  <div class="metric">
    <div class="label">最新成交额</div>
    <div class="value">{h_latest["amount"]/100000000:.2f}<span style="font-size:13px;color:var(--sub)"> 亿港元</span></div>
    <div class="sub">最近交易日</div>
  </div>
</div>

<div class="charts-grid">
  <div class="chart-card">
    <h3>📊 K线走势 <span class="tag tag-a" id="kline-tag">A股 688981.SH</span></h3>
    <div id="kline" class="chart"></div>
  </div>

  <div class="chart-card">
    <h3>📈 收盘价对比 <span class="tag tag-a">A股</span> <span class="tag tag-h">港股</span></h3>
    <div id="line-compare" class="chart"></div>
  </div>

  <div class="chart-card">
    <h3>📊 成交量 <span class="tag tag-a" id="vol-tag">A股</span></h3>
    <div id="volume" class="chart"></div>
  </div>

  <div class="two-col">
    <div class="chart-card">
      <h3>📉 日涨跌幅分布 <span class="tag tag-a" id="dist-tag">A股</span></h3>
      <div id="distribution" class="chart-sm"></div>
    </div>
    <div class="chart-card">
      <h3>💵 成交额趋势 <span class="tag tag-a" id="amount-tag">A股</span></h3>
      <div id="amount" class="chart-sm"></div>
    </div>
  </div>
</div>

<div class="footer">
  数据来源：Tushare | 中芯国际 SMIC | 本看板仅供参考，不构成投资建议
</div>

<script>
const rawData = {data_json};

const marketNames = {{
  a: {{ name: "A股 688981.SH", currency: "¥", volUnit: "手" }},
  h: {{ name: "港股 00981.HK", currency: "HK$", volUnit: "股" }}
}};

// ===== K-line chart =====
const klineChart = echarts.init(document.getElementById('kline'));

function renderKline(market) {{
  const d = rawData[market];
  const ohlc = d.dates.map((date, i) => [date, d.open[i], d.close[i], d.low[i], d.high[i]]);
  const volData = d.dates.map((date, i) => ({{
    value: d.vol[i],
    itemStyle: {{ color: d.close[i] >= d.open[i] ? '#ef4444' : '#10b981' }}
  }}));

  klineChart.setOption({{
    animation: false,
    tooltip: {{
      trigger: 'axis',
      axisPointer: {{ type: 'cross' }},
      formatter: function(params) {{
        const k = params[0];
        const v = params[1];
        const pct = d.pct[k.dataIndex];
        const color = pct >= 0 ? '#ef4444' : '#10b981';
        return `<div style="font-size:13px">
          <b>${{k.axisValue}}</b><br/>
          开盘：${{k.data[1]}}<br/>
          收盘：${{k.data[2]}}<br/>
          最低：${{k.data[3]}}<br/>
          最高：${{k.data[4]}}<br/>
          涨跌：<span style="color:${{color}};font-weight:600">${{pct >= 0 ? '+' : ''}}${{pct.toFixed(2)}}%</span><br/>
          成交量：${{(v.value/10000).toFixed(1)}} 万${{marketNames[market].volUnit}}
        </div>`;
      }}
    }},
    axisPointer: {{ link: [{{ xAxisIndex: 'all' }}] }},
    grid: [
      {{ left: '8%', right: '4%', top: '5%', height: '58%' }},
      {{ left: '8%', right: '4%', top: '70%', height: '22%' }}
    ],
    xAxis: [
      {{ type: 'category', data: d.dates, boundaryGap: false, axisLine: {{ lineStyle: {{ color: '#999' }} }}, axisLabel: {{ fontSize: 11 }} }},
      {{ type: 'category', gridIndex: 1, data: d.dates, axisLabel: {{ show: false }}, axisLine: {{ show: false }}, axisTick: {{ show: false }} }}
    ],
    yAxis: [
      {{ scale: true, splitLine: {{ lineStyle: {{ color: '#f0f0f0' }} }} }},
      {{ gridIndex: 1, splitNumber: 2, axisLabel: {{ show: false }}, axisLine: {{ show: false }}, axisTick: {{ show: false }} }}
    ],
    dataZoom: [
      {{ type: 'inside', xAxisIndex: [0, 1], start: 60, end: 100 }},
      {{ show: true, type: 'slider', xAxisIndex: [0, 1], bottom: '2%', height: 18, start: 60, end: 100, borderColor: '#ddd' }}
    ],
    series: [
      {{
        name: 'K线',
        type: 'candlestick',
        data: ohlc,
        itemStyle: {{
          color: '#ef4444',
          color0: '#10b981',
          borderColor: '#ef4444',
          borderColor0: '#10b981'
        }}
      }},
      {{
        name: '成交量',
        type: 'bar',
        xAxisIndex: 1,
        yAxisIndex: 1,
        data: volData
      }}
    ]
  }}, true);
}}

// ===== Line compare =====
const lineChart = echarts.init(document.getElementById('line-compare'));
lineChart.setOption({{
  animation: false,
  tooltip: {{ trigger: 'axis' }},
  legend: {{ data: ['A股收盘价', '港股收盘价'], top: 0 }},
  grid: {{ left: '6%', right: '4%', bottom: '15%', top: '12%' }},
  xAxis: {{ type: 'category', data: rawData.a.dates, axisLabel: {{ fontSize: 11 }} }},
  yAxis: [
    {{ type: 'value', name: 'A股 (¥)', position: 'left', axisLabel: {{ formatter: '¥{{value}}' }} }},
    {{ type: 'value', name: '港股 (HK$)', position: 'right', axisLabel: {{ formatter: '${{value}}' }} }}
  ],
  dataZoom: [{{ type: 'inside', start: 0, end: 100 }}],
  series: [
    {{
      name: 'A股收盘价',
      type: 'line',
      data: rawData.a.close,
      smooth: true,
      symbol: 'none',
      lineStyle: {{ width: 2, color: '#f59e0b' }},
      areaStyle: {{ color: new echarts.graphic.LinearGradient(0,0,0,1,[{{offset:0,color:'rgba(245,158,11,0.2)'}},{{offset:1,color:'rgba(245,158,11,0)'}}]) }},
      yAxisIndex: 0
    }},
    {{
      name: '港股收盘价',
      type: 'line',
      data: rawData.h.close,
      smooth: true,
      symbol: 'none',
      lineStyle: {{ width: 2, color: '#3b82f6' }},
      areaStyle: {{ color: new echarts.graphic.LinearGradient(0,0,0,1,[{{offset:0,color:'rgba(59,130,246,0.2)'}},{{offset:1,color:'rgba(59,130,246,0)'}}]) }},
      yAxisIndex: 1
    }}
  ]
}});

// ===== Volume =====
const volChart = echarts.init(document.getElementById('volume'));
function renderVol(market) {{
  const d = rawData[market];
  const volData = d.dates.map((date, i) => ({{
    value: d.vol[i],
    itemStyle: {{ color: d.close[i] >= d.open[i] ? '#ef4444' : '#10b981' }}
  }}));
  volChart.setOption({{
    animation: false,
    tooltip: {{
      trigger: 'axis',
      formatter: function(params) {{
        return `${{params[0].axisValue}}<br/>成交量：${{(params[0].value/10000).toFixed(1)}} 万${{marketNames[market].volUnit}}`;
      }}
    }},
    grid: {{ left: '6%', right: '4%', bottom: '15%', top: '8%' }},
    xAxis: {{ type: 'category', data: d.dates, axisLabel: {{ fontSize: 11 }} }},
    yAxis: {{ type: 'value', axisLabel: {{ formatter: function(v) {{ return (v/10000).toFixed(0) + '万'; }} }} }},
    dataZoom: [{{ type: 'inside', start: 0, end: 100 }}],
    series: [{{ type: 'bar', data: volData, barWidth: '60%' }}]
  }}, true);
}}

// ===== Distribution =====
const distChart = echarts.init(document.getElementById('distribution'));
function renderDist(market) {{
  const pct = rawData[market].pct;
  const bins = [
    {{ label: '< -5%', min: -100, max: -5, count: 0 }},
    {{ label: '-5% ~ -3%', min: -5, max: -3, count: 0 }},
    {{ label: '-3% ~ -1%', min: -3, max: -1, count: 0 }},
    {{ label: '-1% ~ 0%', min: -1, max: 0, count: 0 }},
    {{ label: '0% ~ 1%', min: 0, max: 1, count: 0 }},
    {{ label: '1% ~ 3%', min: 1, max: 3, count: 0 }},
    {{ label: '3% ~ 5%', min: 3, max: 5, count: 0 }},
    {{ label: '> 5%', min: 5, max: 100, count: 0 }},
  ];
  pct.forEach(p => {{
    for (const b of bins) {{
      if (p >= b.min && p < b.max) {{ b.count++; break; }}
    }}
  }});
  const colors = bins.map(b => b.min < 0 ? '#10b981' : '#ef4444');

  distChart.setOption({{
    animation: false,
    tooltip: {{ trigger: 'axis' }},
    grid: {{ left: '10%', right: '5%', bottom: '12%', top: '8%' }},
    xAxis: {{ type: 'category', data: bins.map(b => b.label), axisLabel: {{ fontSize: 10, rotate: 30 }} }},
    yAxis: {{ type: 'value', name: '天数' }},
    series: [{{
      type: 'bar',
      data: bins.map((b, i) => ({{ value: b.count, itemStyle: {{ color: colors[i] }} }})),
      barWidth: '70%',
      label: {{ show: true, position: 'top', fontSize: 11 }}
    }}]
  }}, true);
}}

// ===== Amount =====
const amountChart = echarts.init(document.getElementById('amount'));
function renderAmount(market) {{
  const d = rawData[market];
  const divisor = market === 'a' ? 10000 : 100000000;
  const unit = market === 'a' ? '万元' : '亿港元';
  amountChart.setOption({{
    animation: false,
    tooltip: {{
      trigger: 'axis',
      formatter: function(params) {{
        return `${{params[0].axisValue}}<br/>成交额：${{(params[0].value).toFixed(1)}} ${{unit}}`;
      }}
    }},
    grid: {{ left: '8%', right: '4%', bottom: '15%', top: '8%' }},
    xAxis: {{ type: 'category', data: d.dates, axisLabel: {{ fontSize: 10 }} }},
    yAxis: {{ type: 'value', axisLabel: {{ fontSize: 10 }} }},
    dataZoom: [{{ type: 'inside', start: 0, end: 100 }}],
    series: [{{
      type: 'line',
      data: d.amount.map(a => a / divisor),
      smooth: true,
      symbol: 'none',
      lineStyle: {{ width: 2, color: '#8b5cf6' }},
      areaStyle: {{ color: new echarts.graphic.LinearGradient(0,0,0,1,[{{offset:0,color:'rgba(139,92,246,0.25)'}},{{offset:1,color:'rgba(139,92,246,0)'}}]) }}
    }}]
  }}, true);
}}

// Initial render
renderKline('a');
renderVol('a');
renderDist('a');
renderAmount('a');

// Tab switching
document.querySelectorAll('.tab').forEach(tab => {{
  tab.addEventListener('click', () => {{
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    tab.classList.add('active');
    const market = tab.dataset.market;

    if (market === 'both') {{
      document.getElementById('metrics-a').style.display = 'grid';
      document.getElementById('metrics-h').style.display = 'grid';
      document.getElementById('kline-tag').textContent = 'A股 + 港股';
      renderKline('a');
      renderVol('a');
      renderDist('a');
      renderAmount('a');
    }} else {{
      document.getElementById('metrics-a').style.display = market === 'a' ? 'grid' : 'none';
      document.getElementById('metrics-h').style.display = market === 'h' ? 'grid' : 'none';
      document.getElementById('kline-tag').textContent = marketNames[market].name;
      document.getElementById('vol-tag').textContent = marketNames[market].name;
      document.getElementById('dist-tag').textContent = marketNames[market].name;
      document.getElementById('amount-tag').textContent = marketNames[market].name;
      renderKline(market);
      renderVol(market);
      renderDist(market);
      renderAmount(market);
    }}
  }});
}});

// Resize
window.addEventListener('resize', () => {{
  klineChart.resize();
  lineChart.resize();
  volChart.resize();
  distChart.resize();
  amountChart.resize();
}});
</script>

</body>
</html>
"""

with open(OUTPUT, "w", encoding="utf-8") as f:
    f.write(html)

print(f"Dashboard saved to {OUTPUT}")
print(f"A-share: {len(a_data)} trading days, H-share: {len(h_data)} trading days")
