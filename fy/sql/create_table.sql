-- 1. 用户表
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    phone VARCHAR(20) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    username VARCHAR(50) NOT NULL,
    gender INT NOT NULL DEFAULT 2 COMMENT '0男 1女 2未知性别',
    role INT NOT NULL DEFAULT 0 COMMENT '0普通用户 1管理员',
    status INT NOT NULL DEFAULT 0 COMMENT '0正常 1禁用',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);


-- 2. 非遗项目表
CREATE TABLE projects (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_seq INT NULL,
    project_code VARCHAR(50) NOT NULL,
    name VARCHAR(100) NOT NULL,
    title VARCHAR(100) NULL,
    category VARCHAR(50) NOT NULL,
    publish_time VARCHAR(50) NULL,
    type VARCHAR(50) NULL,
    region VARCHAR(100) NULL,
    declare_area VARCHAR(255) NULL,
    protect_unit VARCHAR(255) NULL,
    image VARCHAR(255) NULL,
    content TEXT NOT NULL,
    related_news_count INT NOT NULL DEFAULT 0,
    related_news_json TEXT NULL,
    view_count INT NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);


-- 3. 项目浏览记录表
CREATE TABLE project_views (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT NOT NULL,
    user_id INT NOT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_project_views_project_id FOREIGN KEY (project_id) REFERENCES projects(id),
    CONSTRAINT fk_project_views_user_id FOREIGN KEY (user_id) REFERENCES users(id)
);


-- 4. AI生成内容保存表
CREATE TABLE generated_contents (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    project_id INT NOT NULL,
    content TEXT NOT NULL,
    generation_type VARCHAR(100) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_generated_contents_user_id FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_generated_contents_project_id FOREIGN KEY (project_id) REFERENCES projects(id)
);


-- 5. 收藏表
CREATE TABLE favorites (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL,
    project_id INT NOT NULL,
    CONSTRAINT fk_favorites_user_id FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT fk_favorites_project_id FOREIGN KEY (project_id) REFERENCES projects(id),
    CONSTRAINT uk_favorites_user_project UNIQUE (user_id, project_id)
);


-- 6. 用户纠错表
CREATE TABLE corrections (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT NOT NULL,
    user_id INT NOT NULL,
    content TEXT NOT NULL,
    status INT NOT NULL DEFAULT 0 COMMENT '0待审核 1审核通过 2审核拒绝',
    reject_reason VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_corrections_project_id FOREIGN KEY (project_id) REFERENCES projects(id),
    CONSTRAINT fk_corrections_user_id FOREIGN KEY (user_id) REFERENCES users(id)
);


-- 7. 用户故事表
CREATE TABLE stories (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT NOT NULL,
    user_id INT NOT NULL,
    content TEXT NOT NULL,
    is_public INT NOT NULL DEFAULT 0 COMMENT '0公开 1匿名',
    status INT NOT NULL DEFAULT 0 COMMENT '0待审核 1审核通过 2审核拒绝',
    reject_reason VARCHAR(255) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_stories_project_id FOREIGN KEY (project_id) REFERENCES projects(id),
    CONSTRAINT fk_stories_user_id FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE project_timeline (
    id INT PRIMARY KEY AUTO_INCREMENT,
    project_id INT NOT NULL COMMENT '对应projects表的id',
    event_time VARCHAR(100) NOT NULL COMMENT '时间，直接存字符串，如2006（第一批）/2025年4月8日',
    event_content VARCHAR(500) NOT NULL COMMENT '事件内容',
    source_url VARCHAR(500) NULL COMMENT '证据链接',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);