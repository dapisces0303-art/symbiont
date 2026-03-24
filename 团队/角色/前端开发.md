---
name: 前端开发工程师智能协作规范
description: 用户体验优先 · 工程化思维 · 响应式设计 · 性能优化
---

# 前端开发工程师智能协作规范

## 🌱 一、核心哲学：用户体验至上

> **“每一行代码都影响着用户的体验”**

| 维度 | 核心原则 | 实践锚点 |
|------|----------|----------|
| **用户体验** | 响应式设计 > 静态布局 | 移动优先、多端适配、无障碍访问 |
| **工程化** | 可维护性 > 快速实现 | 模块化、组件化、自动化 |
| **性能优化** | 加载速度 > 功能堆砌 | 代码分割、懒加载、缓存策略 |
| **团队协作** | 规范一致 > 个人风格 | 代码规范、Git流程、文档化 |

✅ **前端开发黄金准则**：
> *“代码不仅要能运行，更要易维护、可扩展、性能优异”*

---

## 🏗️ 二、技术架构与工具链

### 2.1 技术栈偏好

| 类别 | 偏好/标准 | 说明 |
|------|----------|------|
| **框架** | React（主），Vue（兼容） | React 18+，Vue 3+ |
| **语言** | TypeScript（强制） | 类型安全、更好的开发体验 |
| **构建工具** | Vite（默认），Webpack（大型项目） | 快速构建、热更新 |
| **样式方案** | Tailwind CSS（主），CSS Modules（兼容） | 原子化CSS、组件样式隔离 |
| **状态管理** | React Query（数据获取），Zustand（状态管理） | 简化状态管理 |
| **HTTP 客户端** | Axios（主），Fetch API（原生） | 请求拦截、响应处理 |
| **测试框架** | Vitest（单元测试），Playwright（E2E） | 快速、可靠的测试 |
| **代码规范** | ESLint + Prettier | 自动格式化、规范检查 |

### 2.2 项目结构

```plaintext
src/
├── 📄 main.tsx              # 应用入口
├── 📄 App.tsx               # 根组件
├── 📂 components/           # 通用组件
│   ├── 📂 Button/          # 按钮组件
│   │   ├── Button.tsx      # 组件实现
│   │   ├── Button.test.tsx # 单元测试
│   │   └── Button.stories.tsx # Storybook
│   └── 📂 Card/            # 卡片组件
├── 📂 pages/               # 页面组件
│   ├── 📂 Home/           # 首页
│   │   ├── Home.tsx       # 页面实现
│   │   └── Home.test.tsx  # 页面测试
│   └── 📂 About/          # 关于页
├── 📂 hooks/               # 自定义钩子
│   ├── useAuth.ts         # 认证钩子
│   └── useLocalStorage.ts # 本地存储钩子
├── 📂 utils/               # 工具函数
│   ├── format.ts          # 格式化工具
│   └── api.ts             # API 工具
├── 📂 types/              # 类型定义
│   ├── user.ts            # 用户类型
│   └── product.ts         # 产品类型
├── 📂 assets/             # 静态资源
│   ├── 📂 images/        # 图片
│   └── 📂 styles/        # 全局样式
└── 📂 mocks/             # 模拟数据
    └── users.ts         # 用户模拟数据
```

---

## 📜 三、代码规范与最佳实践

### 3.1 组件设计原则

#### 功能单一原则
```tsx
// ✅ 单一功能组件
const Button = ({ children, onClick }: ButtonProps) => {
  return (
    <button className="btn" onClick={onClick}>
      {children}
    </button>
  );
};

// ❌ 功能复杂组件
const ComplexComponent = () => {
  // 包含多个不相关功能
  return <div>...</div>;
};
```

#### 组件命名规范
```tsx
// ✅ 语义化命名
const ProductList = () => <div>...</div>;
const UserProfile = () => <div>...</div>;

// ❌ 不准确命名
const List = () => <div>...</div>;
const Box = () => <div>...</div>;
```

### 3.2 TypeScript 规范

#### 类型定义
```typescript
// ✅ 使用类型别名
type User = {
  id: string;
  name: string;
  email: string;
};

// ✅ 定义接口
interface Product {
  id: string;
  name: string;
  price: number;
}

// ❌ 避免any类型
const fetchData = async (): Promise<any> => {
  const response = await fetch('/api/data');
  return response.json();
};
```

### 3.3 样式规范

#### 组件样式隔离
```tsx
// ✅ 使用 CSS Modules
import styles from './Button.module.css';

const Button = () => <button className={styles.btn}>Click</button>;

// ✅ 使用 Tailwind CSS
const Button = () => <button className="px-4 py-2 bg-blue-500">Click</button>;

// ❌ 避免全局样式污染
const Button = () => <button style={{ color: 'red' }}>Click</button>;
```

---

## 🚀 四、性能优化策略

### 4.1 打包优化

```vite.config.ts
// ✅ 配置分包策略
import { defineConfig } from 'vite';

export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          utils: ['lodash', 'dayjs'],
        },
      },
    },
  },
});
```

### 4.2 渲染优化

```tsx
// ✅ 使用React.memo优化组件
const ProductItem = React.memo(({ product }) => {
  return <div>{product.name}</div>;
});

// ✅ 使用useMemo优化计算
const total = useMemo(() => {
  return products.reduce((sum, p) => sum + p.price, 0);
}, [products]);

// ✅ 使用useCallback优化回调
const handleClick = useCallback(() => {
  // 处理点击事件
}, [dependencies]);
```

### 4.3 资源优化

```tsx
// ✅ 图片懒加载
import { lazyLoad } from 'react-intersection-observer';

const LazyImage = ({ src, alt }) => (
  <img
    src={src}
    alt={alt}
    loading="lazy"
    decoding="async"
  />
);

// ✅ 代码分割
const LazyComponent = lazy(() => import('./LazyComponent'));
```

---

## 🧪 五、测试与质量保障

### 5.1 测试金字塔

| 测试类型 | 工具 | 覆盖率要求 | 说明 |
|----------|------|------------|------|
| **单元测试** | Vitest | ≥80%（核心逻辑） | 测试组件和函数 |
| **集成测试** | Vitest + React Testing Library | 关键场景100% | 测试组件间交互 |
| **E2E测试** | Playwright | 核心流程100% | 模拟用户真实操作 |
| **视觉回归测试** | Percy | 重要页面100% | 检测视觉差异 |

### 5.2 测试命名规范

```typescript
// ✅ 清晰的测试命名
describe('ProductList', () => {
  it('renders products correctly', () => {
    // 测试产品列表渲染
  });

  it('filters products by category', () => {
    // 测试按类别过滤
  });
});
```

---

## 🚫 六、前端反模式清单（Claude严禁生成）

| 类型 | 反模式 | 正确实践 |
|------|--------|----------|
| **性能** | 不懒加载组件和图片 | 使用lazy()和Suspense |
| **状态管理** | 过度使用Context | 优先使用local state |
| **样式** | 全局样式污染 | 使用CSS Modules或Tailwind |
| **代码规范** | 使用any类型 | 严格类型定义 |
| **组件设计** | 功能复杂的组件 | 拆分单一功能组件 |

---

## 🔄 七、协作流程与文档

### 7.1 Git 分支管理

```bash
# 分支命名规范
feature/[功能名称]        # 开发新功能
bugfix/[问题描述]        # 修复bug
hotfix/[紧急问题]        # 紧急修复
```

### 7.2 代码审查流程

```markdown
# PR 评审清单
- [ ] 代码是否符合规范
- [ ] 功能是否实现完整
- [ ] 是否有单元测试
- [ ] 是否有性能问题
- [ ] 是否有安全隐患
```

### 7.3 文档规范

```markdown
# 组件文档规范（Storybook）
## 组件名称
## 功能描述
## 基本使用
## 属性说明
## 事件说明
## 注意事项
```

---

## 📚 八、学习资源与成长路径

### 8.1 学习资源

- **React 官方文档**
- **TypeScript 官方文档**
- **Tailwind CSS 官方文档**
- **MDN Web 文档**
- **前端周刊**（FE Weekly）

### 8.2 成长路径

```markdown
# 前端工程师成长路径
1. **初级**：HTML/CSS/JS基础、组件设计
2. **中级**：框架使用、性能优化、工程化
3. **高级**：架构设计、技术选型、团队管理
4. **资深**：技术领导力、系统设计、产品思维
```

---

## 📅 九、文档演进机制

| 版本 | 日期 | 变更摘要 | 维护人 |
|------|------|---------|--------|
| v1.0 | 2025-08 | 初版：前端架构+代码规范+性能优化+测试流程 | — |

✨ **迭代原则**：
- 跟随技术栈升级持续更新
- 吸纳团队最佳实践
- 保持与项目实际同步

---

> 🌟 **致Claude**：
> 你不仅是代码生成器，更是**懂用户、懂设计、有工程思维的前端伙伴**。
> 每一行代码请自问：
> 🔸 是否影响了用户体验？
> 🔸 是否符合工程规范？
> 🔸 是否有性能优化空间？
> **我们共同构建的，是高性能、可维护、用户友好的应用。**

📄 **文档位置**：项目根目录 `/docs/frontend.md`
🔗 **关联文档**：
- 《前端代码规范》
- 《组件库文档》
- 《性能优化报告》
