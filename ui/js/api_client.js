/**
 * API Client - 封装所有后端 API 调用
 * 职责单一：处理 HTTP 请求、认证、错误处理
 */
class ApiClient {
    constructor(basePath = '') {
        this.basePath = basePath || '';
        this.authHeader = null;
    }

    /**
     * 设置 Basic Auth 凭证
     */
    setCredentials(username, password) {
        const token = btoa(`${username}:${password}`);
        this.authHeader = `Basic ${token}`;
    }

    /**
     * 构建请求头
     */
    _headers() {
        const headers = {
            'Content-Type': 'application/json'
        };
        if (this.authHeader) {
            headers['Authorization'] = this.authHeader;
        }
        return headers;
    }

    /**
     * 通用请求方法
     */
    async _request(endpoint, options = {}) {
        const url = `${this.basePath}api${endpoint}`;
        const config = {
            headers: this._headers(),
            ...options
        };

        const response = await fetch(url, config);

        if (!response.ok) {
            const errorData = await response.json().catch(() => ({}));
            throw new Error(errorData.detail || errorData.error || `HTTP ${response.status}`);
        }

        // 导出接口返回流，不解析 JSON
        const contentType = response.headers.get('Content-Type') || '';
        if (contentType.includes('text/csv') || contentType.includes('text/plain') ||
            contentType.includes('application/octet-stream')) {
            return { ok: true, blob: await response.blob(), contentType };
        }

        return response.json();
    }

    // ========== 数据库信息 ==========

    /** 获取数据库概览 */
    async getDbInfo() {
        return this._request('/info');
    }

    // ========== 表管理 ==========

    /** 获取表列表 */
    async getTables() {
        return this._request('/tables');
    }

    /** 获取表结构 */
    async getTableSchema(tableName) {
        return this._request(`/tables/${tableName}/schema`);
    }

    // ========== 行数据 ==========

    /** 分页查询行数据 */
    async getRows(tableName, params = {}) {
        const qs = new URLSearchParams();
        if (params.page) qs.set('page', params.page);
        if (params.page_size) qs.set('page_size', params.page_size);
        if (params.sort_by) qs.set('sort_by', params.sort_by);
        if (params.sort_order) qs.set('sort_order', params.sort_order);
        if (params.search) qs.set('search', params.search);

        return this._request(`/tables/${tableName}/rows?${qs.toString()}`);
    }

    /** 插入新行 */
    async insertRow(tableName, data) {
        return this._request(`/tables/${tableName}/rows`, {
            method: 'POST',
            body: JSON.stringify({ data })
        });
    }

    /** 更新行 */
    async updateRow(tableName, rowId, data) {
        return this._request(`/tables/${tableName}/rows/${rowId}`, {
            method: 'PATCH',
            body: JSON.stringify({ data })
        });
    }

    /** 删除行 */
    async deleteRow(tableName, rowId) {
        return this._request(`/tables/${tableName}/rows/${rowId}`, {
            method: 'DELETE'
        });
    }

    // ========== SQL 查询 ==========

    /** 执行 SQL 查询 */
    async executeQuery(sql, page = 1, pageSize = 25) {
        const qs = new URLSearchParams();
        qs.set('page', page);
        qs.set('page_size', pageSize);
        return this._request(`/query?${qs.toString()}`, {
            method: 'POST',
            body: JSON.stringify({ sql })
        });
    }

    // ========== 导出 ==========

    /** 导出表数据 */
    async exportTable(tableName, format = 'csv') {
        return this._request(`/tables/${tableName}/export?format=${format}`);
    }
}

// 全局单例
window.apiClient = new ApiClient();
