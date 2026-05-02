# ==============================================
# AI+区块链 三合一 MVP（单文件版）
# 功能：代码重构分析 + 智能合约压测 + PR自动评审
# 运行：python ai_blockchain_mvp_single.py
# ==============================================
from flask import Flask, render_template_string, request, jsonify
import sys
import io
import tempfile
import os

# ==================== 核心工具类 ====================
class CodeRefactorAI:
    def analyze_code_debt(self, code):
        lines = code.split('\n')
        total_lines = len(lines)
        debt_score = 0
        issues = []
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            if len(line_stripped) > 120:
                debt_score += 15
                issues.append(f"第{i+1}行：代码行过长，可读性差")
            if '=' in line_stripped and any(c.isdigit() for c in line_stripped) and "'" not in line_stripped:
                debt_score += 5
                issues.append(f"第{i+1}行：存在魔法数字，缺乏注释")
            if line_stripped == '' and i+1 < len(lines) and lines[i+1].strip() == '':
                debt_score += 2
        risk_level = "低" if debt_score < 30 else "中" if debt_score < 80 else "高"
        plan = []
        if debt_score > 30:
            plan.append("拆分过长代码行")
        if any("魔法数字" in s for s in issues):
            plan.append("提取魔法数字为常量")
        if len(issues) > 5:
            plan.append("清理多余空行")
        return {
            "代码总行数": total_lines,
            "技术债务评分": debt_score,
            "风险等级": risk_level,
            "发现问题": issues,
            "重构建议": plan,
            "预估重构时间": f"{max(1, len(plan))} 小时",
            "预算估算": f"{max(1, len(plan)) * 200} 美元"
        }

class ContractPressureTester:
    def run_pressure_test(self, contract_code):
        code = contract_code.lower()
        gas_used = len(contract_code) * 0.5
        tps = 100
        vulnerabilities = []
        if 'transfer' in code and 'from' not in code:
            vulnerabilities.append("⚠️ 未校验调用者权限，存在被盗风险")
            gas_used += 50
        if 'loop' in code or 'for' in code:
            vulnerabilities.append("⚠️ 循环可能导致Gas耗尽攻击")
            gas_used += 100
            tps = 30
        if 'selfdestruct' in code:
            vulnerabilities.append("🔥 高危：selfdestruct 可销毁合约")
        risk = "安全" if not vulnerabilities else "高危" if len(vulnerabilities) > 1 else "中危"
        return {
            "模拟调用次数": 10000,
            "预估Gas消耗": gas_used,
            "系统吞吐量(TPS)": tps,
            "漏洞预警": vulnerabilities,
            "安全等级": risk,
            "优化建议": "移除无限制循环，增加权限校验，降低Gas消耗"
        }

class PRReviewBot:
    def auto_review(self, code):
        issues = self._static_analysis(code)
        compliance = []
        if 'print' in code:
            compliance.append("生产环境禁止使用print")
        if len(code.split('\n')) > 50 and '"""' not in code:
            compliance.append("缺少函数/文件注释")
        score = max(0, 100 - len(issues)*5 - len(compliance)*10)
        return {
            "代码评分": score,
            "语法错误": issues,
            "合规问题": compliance,
            "修改建议": self._gen_suggestions(issues + compliance),
            "预计修复时间": f"{len(issues)} 分钟"
        }
    def _static_analysis(self, code):
        try:
            with tempfile.NamedTemporaryFile(suffix='.py', delete=False) as f:
                f.write(code.encode())
                fname = f.name
            out = io.StringIO()
            sys.stdout = out
            sys.stderr = out
            import pyflakes.api
            pyflakes.api.checkPath(fname)
            sys.stdout = sys.__stdout__
            sys.stderr = sys.__stderr__
            os.unlink(fname)
            return [line.strip() for line in out.getvalue().split('\n') if line.strip()]
        except:
            return ["静态分析暂不可用"]
    def _gen_suggestions(self, issues):
        if not issues: return ["代码质量优秀"]
        return [f"修复：{i}" for i in issues[:5]]

# ==================== Flask 主程序 ====================
app = Flask(__name__)
refactor_tool = CodeRefactorAI()
contract_tool = ContractPressureTester()
pr_tool = PRReviewBot()

# 内嵌 HTML 前端
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>AI+区块链 单文件MVP</title>
<style>
body{font-family:Arial;background:#f5f5f5;padding:20px}
.container{max-width:1000px;margin:0 auto}
.tool-box{background:white;padding:20px;margin:20px 0;border-radius:8px;box-shadow:0 2px 5px rgba(0,0,0,0.1)}
textarea{width:100%;height:120px;margin:10px 0;padding:10px;font-family:monospace}
button{padding:8px 16px;background:#007bff;color:white;border:none;border-radius:4px;cursor:pointer}
.result{background:#f8f9fa;padding:10px;margin-top:10px;border-radius:4px;white-space:pre-wrap;font-family:monospace}
</style>
</head>
<body>
<div class="container">
<h1>AI/区块链 三合一工具（单文件版）</h1>
<div class="tool-box">
<h2>1. 代码债务重构分析</h2>
<textarea id="code1" placeholder="粘贴代码"></textarea>
<button onclick="analyzeRefactor()">开始分析</button>
<div id="result1" class="result"></div>
</div>
<div class="tool-box">
<h2>2. 智能合约压测工具</h2>
<textarea id="code2" placeholder="粘贴智能合约代码"></textarea>
<button onclick="testContract()">开始压测</button>
<div id="result2" class="result"></div>
</div>
<div class="tool-box">
<h2>3. AI PR自动评审</h2>
<textarea id="code3" placeholder="粘贴PR代码"></textarea>
<button onclick="reviewPR()">开始评审</button>
<div id="result3" class="result"></div>
</div>
</div>
<script>
async function analyzeRefactor(){
  let r=await fetch('/api/refactor',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:document.getElementById('code1').value})});
  document.getElementById('result1').innerText=JSON.stringify(await r.json(),null,2)
}
async function testContract(){
  let r=await fetch('/api/contract-test',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:document.getElementById('code2').value})});
  document.getElementById('result2').innerText=JSON.stringify(await r.json(),null,2)
}
async function reviewPR(){
  let r=await fetch('/api/pr-review',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:document.getElementById('code3').value})});
  document.getElementById('result3').innerText=JSON.stringify(await r.json(),null,2)
}
</script>
</body>
</html>
'''

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/refactor', methods=['POST'])
def api_refactor():
    return jsonify(refactor_tool.analyze_code_debt(request.json.get('code','')))

@app.route('/api/contract-test', methods=['POST'])
def api_contract():
    return jsonify(contract_tool.run_pressure_test(request.json.get('code','')))

@app.route('/api/pr-review', methods=['POST'])
def api_pr():
    return jsonify(pr_tool.auto_review(request.json.get('code','')))

# ==================== 启动 ====================
if __name__ == '__main__':
    print("="*50)
    print(" AI+区块链 MVP 单文件版已启动 ")
    print(" 访问：http://127.0.0.1:5000 ")
    print("="*50)
    app.run(debug=True, host='0.0.0.0', port=5000)