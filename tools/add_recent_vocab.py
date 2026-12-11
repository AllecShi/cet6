import sys
sys.stdout.reconfigure(encoding='utf-8')
W = 'D:/Download/CET6/writing/mined_vocab.tex'
s = open(W, encoding='utf-8').read()
add_w = r'''\subsection{求职、网络与创造力（2024--2026）}

\begin{center}
\renewcommand{\arraystretch}{1.2}
\begin{tabularx}{\linewidth}{X X}
\toprule
proactive 积极主动的 & hands-on experience 实践经验 \\
sought-after 备受青睐的 & interpersonal skills 人际交往能力 \\
self-discovery 自我发现 & a turning point 转折点 \\
misinformation 虚假信息 & cyberbullying 网络欺凌 \\
verify 核实 & stay away from 远离 \\
come up with 想出 & originality 独创性 \\
stifle 压制（创造力） & get stuck 陷入困境 \\
time-honored 历史悠久的 & a sense of belonging 归属感 \\
take active steps to 采取积极措施 & stay on track 走在正轨上 \\
\bottomrule
\end{tabularx}
\end{center}

\textbf{可借用的句子}（2026 年解析册）：\en{This sense of responsibility serves as both a compass for personal growth and a glue for our society.}（责任感既是个人成长的指南针，也是凝聚社会的黏合剂。）

'''
marker = r'\begin{mythbox}[易错提醒：解析册里的不当用法]'
assert s.count(marker) == 1
s = s.replace(marker, add_w + marker)
open(W, 'w', encoding='utf-8').write(s)

T = 'D:/Download/CET6/translation/mined_vocab.tex'
t = open(T, encoding='utf-8').read()
old = r'infrastructure construction 基础设施建设 & residents' + "'" + r' satisfaction 居民满意度 \\'
new = old + r'''
manned spaceflight 载人航天 & carrier rocket 运载火箭 \\
space probe 太空探测器 & extravehicular activity 出舱活动 \\
in orbit 在轨 & make breakthroughs 取得突破 \\
smart port 智慧港口 & green shipping 绿色航运 \\
logistics system 物流体系 & a global hub 国际枢纽 \\
energy conservation and emission reduction 节能减排 & the Yangtze River Economic Belt 长江经济带 \\'''
assert t.count(old) == 1
t = t.replace(old, new)
open(T, 'w', encoding='utf-8').write(t)
print('ok')
