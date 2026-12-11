import sys
sys.stdout.reconfigure(encoding='utf-8')
P = 'D:/Download/CET6/writing/真题/范文.tex'
s = open(P, encoding='utf-8').read()
R = [
 # 自律 保底
 ('We should go to bed early and do exercise regularly. Third,',
  'We should go to bed early and do exercise regularly. A healthy body gives us more energy for study. Third,'),
 ('Let us start from small things today.',
  'It is hard at first, but it will become a good habit if we keep it up. Let us start from small things today.'),
 # 社会实践 保底
 ('If we only study books, we will not know what society needs.',
  'If we only study books, we will not know what society needs. And if we only do practice, we will not have enough knowledge to solve real problems.'),
 # AI 保底
 ('and their creativity will become weaker.',
  'and their creativity will become weaker. They may even lose interest in creating things.'),
 ('We should use AI as a helper, not as a replacement for our own thinking.',
  'We should use AI as a helper, not as a replacement for our own thinking. In this way, AI can make us more creative, not less.'),
 # 社交媒体 保底
 ('We should limit our screen time, for example, to no more than two hours a day.',
  'We should limit our screen time, for example, to no more than two hours a day. We can also use it to learn useful things, such as English or cooking.'),
 ('Before we share a piece of news, we should check whether it is true.',
  'Before we share a piece of news, we should check whether it is true. False news can spread very fast and hurt many people.'),
 # 社交媒体 提分
 ('problems such as addiction, the spread of rumors and online violence.',
  'problems such as addiction, the spread of rumors and online violence. \\up{Learning to use it wisely} has therefore become a basic skill for everyone.'),
 ('respect others\' privacy and \\up{refrain from} posting offensive comments.',
  'respect others\' privacy and \\up{refrain from} posting offensive comments. A short pause before posting can \\up{prevent a great deal of} misunderstanding.'),
 # 文化 保底
 ('we feel proud of our country.',
  'we feel proud of our country. These are the treasures of our nation.'),
 ('and I felt confident when I answered their questions.',
  'and I felt confident when I answered their questions. Some of them even wanted to learn calligraphy from me.'),
 ('Only when we understand our own culture can we be truly confident in the world.',
  'We should also share our culture with people from other countries. Only when we understand our own culture can we be truly confident in the world.'),
 # 文化 提分
 ('can we stand firm in a globalized world.',
  'can we stand firm in a globalized world. After all, true confidence \\up{comes from} true understanding.'),
 # 环保 保底
 ('and there are shared bikes everywhere.',
  'and there are shared bikes everywhere. Many supermarkets no longer give out free plastic bags.'),
 ('Small actions can make a big difference.',
  'Small actions can make a big difference. For example, we can turn off the tap while brushing our teeth.'),
]
for old, new in R:
    assert s.count(old) == 1, old
    s = s.replace(old, new)
open(P, 'w', encoding='utf-8').write(s)
print('ok', len(R))
