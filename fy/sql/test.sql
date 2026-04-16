INSERT INTO users (id, phone, password, username, gender, role, status, created_at) VALUES
(1, '13800000001', '123456', '管理员', 0, 1, 0, NOW()),
(2, '13800000002', '123456', '张三', 0, 0, 0, NOW()),
(3, '13800000003', '123456', '李四', 1, 0, 0, NOW()),
(4, '13800000004', '123456', '王五', 0, 0, 0, NOW()),
(5, '13800000005', '123456', '赵六', 2, 0, 0, NOW());

INSERT INTO project_views (id, project_id, user_id, created_at) VALUES
(1, 1, 2, NOW()),
(2, 1, 3, NOW()),
(3, 1, 4, NOW()),
(4, 3, 2, NOW()),
(5, 3, 3, NOW()),
(6, 3, 5, NOW()),
(7, 5, 2, NOW()),
(8, 5, 4, NOW());


INSERT INTO generated_contents (id, user_id, project_id, content, generation_type, created_at, updated_at) VALUES
(1, 2, 1, '苗族古歌是苗族文化中极具代表性的口头传统，它不仅是一种古老的叙事形式，更是一部记录民族记忆的活历史。', '讲解稿', NOW(), NOW()),
(2, 2, 3, '苏绣是中国传统刺绣艺术的重要代表，以精细雅洁著称，体现了江南文化的独特审美。', '科普版', NOW(), NOW()),
(3, 3, 5, '皮影戏是一种兼具表演与视觉艺术的传统戏剧，适合改写成校园讲解稿。', '故事版', NOW(), NOW()),
(4, 4, 1, '苗族古歌记录了苗族人民关于世界、人类和迁徙的集体记忆，具有重要文化价值。', '短视频脚本', NOW(), NOW());

INSERT INTO favorites (id, user_id, project_id) VALUES
(1, 2, 1),
(2, 2, 3),
(3, 3, 5),
(4, 4, 3),
(5, 5, 1);

INSERT INTO corrections (id, project_id, user_id, content, status, reject_reason, created_at) VALUES
(1, 1, 2, '这里的公布时间写错了，应该是2006年第一批。', 0, NULL, NOW()),
(2, 3, 3, '建议补充苏绣保护单位的完整名称。', 1, NULL, NOW()),
(3, 5, 4, '皮影戏的地区说明不够准确，建议补充具体流派。', 2, '所提内容缺少依据，暂不通过。', NOW()),
(4, 1, 5, '苗族古歌的介绍中可以增加其演唱场景说明。', 1, NULL, NOW());

INSERT INTO stories (id, project_id, user_id, content, is_public, status, reject_reason, created_at) VALUES
(1, 3, 2, '小时候，外婆总会一边绣花一边给我讲苏绣的故事。她说，一针一线里藏着的不只是图案，还有一代代人对生活的热爱。', 0, 1, NULL, NOW()),
(2, 1, 3, '我第一次听到苗族古歌时，被那种苍茫悠远的感觉深深吸引，也更理解非遗背后的民族记忆。', 1, 1, NULL, NOW()),
(3, 5, 4, '在一次校园活动中，我第一次接触皮影戏，觉得它既神奇又有趣。', 0, 0, NULL, NOW()),
(4, 3, 5, '我在博物馆看到苏绣作品时，被细腻的针法震撼了。', 1, 2, '内容较短，建议补充更完整的个人经历。', NOW());

UPDATE projects
SET view_count = FLOOR(1 + RAND() * 5000)
WHERE id BETWEEN 1 AND 3600;


-- 时间轴数据
INSERT INTO project_timeline (project_id, event_time, event_content, source_url) VALUES
(1, '2006（第一批）', '列入国家级非遗名录', 'https://www.mct.gov.cn/whzx/ggtz/200606/t20060609_694679.htm'),
(1, '2025年3月', '发现传承断层风险', 'https://www.spp.gov.cn/spp/dfjcdt/202509/t20250925_707473.shtml'),
(1, '2025年4月8日', '启动保护整改', 'https://www.spp.gov.cn/spp/dfjcdt/202509/t20250925_707473.shtml'),
(1, '2025年4月12日', '举办绘本分享会', 'https://www.spp.gov.cn/spp/dfjcdt/202509/t20250925_707473.shtml');

INSERT INTO project_timeline (project_id, event_time, event_content, source_url) VALUES
(9, '2006（第一批）', '列入国家级非遗名录', 'https://www.mct.gov.cn/whzx/ggtz/200606/t20060609_694679.htm'),
(9, '2007年', '列入江苏省级非遗名录', 'https://www.changzhou.gov.cn/gi_news/133993705261852'),
(9, '2011年11月', '举办两岸白蛇传研讨活动', 'https://www.ihchina.cn/project_details/9858.html'),
(9, '2013年11月', '签署城市保护联盟盟约', 'https://www.ihchina.cn/project_details/9858.html');
INSERT INTO project_timeline (project_id, event_time, event_content, source_url) VALUES
(9, '2024年10月30日', '白蛇传文化展示持续开放', 'https://www.rmzxw.com.cn/c/2024-10-30/3627013.shtml?n2m=1'),
(9, '2025年9月12日', '白蛇传IP融入文旅建设', 'https://www.jsxc.gov.cn/xcdt/202509/t20250912_86614.shtml');

INSERT INTO project_timeline (project_id, event_time, event_content, source_url) VALUES
(11, '2002年', '研究会成立', 'https://www.wuxi.gov.cn/doc/2023/07/15/4057701.shtml'),
(11, '2003年3月', '成立梁祝申遗领导小组', 'https://www.yixing.gov.cn/doc/2008/08/27/636620.shtml'),
(11, '2006（第一批）', '列入国家级非遗名录', 'https://www.mct.gov.cn/whzx/ggtz/200606/t20060609_694679.htm'),
(11, '2022年', '建设梁祝文化教育传承基地', 'https://www.yixing.gov.cn/doc/2022/08/01/1079315.shtml'),
(11, '2024年9月', '课外读物首发', 'https://www.yixing.gov.cn/doc/2024/09/27/1259655.shtml');

INSERT INTO project_timeline (project_id, event_time, event_content, source_url) VALUES
(17, '公元前550年', '杞梁战死，传说滥觞', 'https://www.ihchina.cn/art/detail/id/12192.html'),
(17, '西汉时期', '出现“哭城而崩”记载', 'https://www.ihchina.cn/art/detail/id/12192.html'),
(17, '2006（第一批）', '列入国家级非遗名录', 'https://www.mct.gov.cn/whzx/ggtz/200606/t20060609_694679.htm'),
(17, '2009年5月', '举办学术研讨会', 'https://wh.zibo.gov.cn/art/2017/6/12/art_260_1606523.html'),
(17, '2021年3月', '登上央视专题节目', 'https://tv.cctv.com/2021/03/23/VIDE29BFocJ28cPAhsWn14yd210323.shtml'),
(17, '2023年10月31日', '重新认定保护单位', 'https://zwgk.mct.gov.cn/zfxxgkml/fwzwhyc/202311/P020231102585984284438.xls'),
(17, '2024年12月', '收录于淄博最新非遗名录汇总', 'https://wh.zibo.gov.cn/gongkai/channel_c_5f9fa491ab327f36e4c13060_n_1605682607.5416/doc_6758f4cba671cb1cd04b453d.html');

