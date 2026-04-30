<template>
    <view class="page-wrapper">
        <view class="motor-page">
            <!-- 标题 -->
            <view class="title-bar">
                <button class="back-btn" @tap="goBack">‹</button>
                <text class="title">{{ $t('motorSettings') }}</text>
                <view class="title-placeholder"></view>
            </view>

            <scroll-view class="page-scroll" scroll-y="true">
                <!-- 主面板 -->
                <view class="main-panel">
                    <!-- 参数面板 -->
                    <view class="param-panel">
                        <view class="param-header">
                            <text class="panel-title">{{ $t('parameterSettings') }}</text>
                            <button class="toggle-btn" @click="toggleParamPanel">
                                {{ isParamPanelExpanded ? '▼' : '▶' }}
                            </button>
                        </view>

                        <view v-if="isParamPanelExpanded" class="param-body">
                            <view class="segment-toolbar">
                                <button class="action-button" @click="addSegment">{{ $t('addSegment') }}</button>
                                <button class="action-button" @click="deletePickerIndex = null; showDeleteDialog = true">{{ $t('deleteSegment') }}</button>
                                <button class="action-button" @click="showLoopDialog = true">
                                    {{ ($t('loopCount') || '循环次数')  + displayLoopCount }}
                                </button>
                                <button class="action-button" @click="confirmSettings">{{ $t('confirmSettings') }}</button>
                                <text class="segment-count">{{ segments.length }} {{ $t('segment') }}</text>
                            </view>

                            <scroll-view class="segment-scroll" scroll-y="true">
                                <view class="segment-list">
                                    <view class="segment-item" v-for="(seg, idx) in segments" :key="seg.id">
                                        <view class="segment-title">
                                            {{ $t('segmentNumber').replace('{index}', idx + 1) }}
                                        </view>

                                        <view class="segment-field">
                                            <text class="field-label">{{ $t('rotationDirection') }}</text>
                                        
                                            <view class="direction-options">
                                                <view
                                                    class="direction-option"
                                                    :class="{ active: seg.direction === 'cw' }"
                                                    @click="setSegmentDirection(idx, 'cw')"
                                                >
                                                    <view class="direction-dot"></view>
                                                    <text class="direction-text">{{ $t('clockwise') }}</text>
                                                </view>
                                        
                                                <view
                                                    class="direction-option"
                                                    :class="{ active: seg.direction === 'ccw' }"
                                                    @click="setSegmentDirection(idx, 'ccw')"
                                                >
                                                    <view class="direction-dot"></view>
                                                    <text class="direction-text">{{ $t('counterclockwise') }}</text>
                                                </view>
                                            </view>
                                        </view>

                                        <view class="segment-field">
                                            <text class="field-label">{{ $t('speed') }}</text>
                                            <input class="input" type="number" v-model.number="seg.speed" @input="persistSegments" />
                                        </view>
                                        
                                        <view class="segment-field">
                                            <text class="field-label">{{ $t('time') }}</text>
                                            <input class="input" type="number" v-model.number="seg.time" @input="persistSegments" />
                                        </view>
                                    </view>
                                </view>
                            </scroll-view>
                        </view>
                    </view>

                    <!-- 行为按钮 -->
                    <view class="action-buttons">
                        <button @click="toggleBluetoothConnection" class="action-button">
                            {{ isBluetoothConnected ? $t('disconnectBluetooth') : $t('connectBluetooth') }}
                        </button>

                        <button @click="toggleServo" :disabled="!isBluetoothConnected" class="action-button">
                            {{ isServoEnabled ? $t('stopServo') : $t('startServo') }}
                        </button>

                        <button @click="toggleRun" :disabled="!isBluetoothConnected" class="action-button">
                            {{ isRunning ? $t('stopRunning') : $t('startRunning') }}
                        </button>

                        <button @click="openPlanSettings" class="action-button">
                            {{ $t('planSettings') }}
                        </button>
                    </view>

                    <view v-if="errorMessage" class="error-message">{{ errorMessage }}</view>

                    <!-- 状态监控区域 -->
                    <view class="status-panel">
                        <view class="status-header">
                            <text class="status-title">{{ $t('motorStatusMonitoring') }}</text>
                            <view class="status-indicator" :class="{ online: isBluetoothConnected, offline: !isBluetoothConnected }"></view>
                        </view>

                        <view class="status-content">
                            <view class="status-item">
                                <text class="status-label">{{ $t('currentSegment') }}</text>
                                <text class="status-value">{{ currentSegment }}/{{ totalSegments }}</text>
                            </view>

                            <view class="status-item">
                                <text class="status-label">{{ $t('currentSpeed') }}</text>
                                <text class="status-value">{{ currentSpeed }} r/min</text>
                            </view>

                            <view class="status-item">
                                <text class="status-label">{{ $t('direction') }}</text>
                                <text class="status-value">{{ currentDirection === '停止' ? $t('stopped') : currentDirection }}</text>
                            </view>

                            <view class="status-item">
                                <text class="status-label">{{ $t('elapsedTime') }}</text>
                                <text class="status-value">{{ elapsedTime }}s</text>
                            </view>

                            <view class="status-item status-item-full">
                                <text class="status-label">{{ $t('remainingTime') }}</text>
                                <text class="status-value">{{ remainingTime }}s</text>
                            </view>
                        </view>
                    </view>
                </view>

                <!-- 控制台区域 -->
                <view class="console-panel" :class="{ expanded: isConsoleExpanded }">
                    <view class="console-header" @click="toggleConsole">
                        <text class="console-title">{{ $t('console') }}</text>
                        <text class="console-toggle">{{ isConsoleExpanded ? '▼' : '▶' }}</text>
                    </view>

                    <scroll-view v-if="isConsoleExpanded" class="console-content" scroll-y="true">
                        <view v-for="(log, index) in consoleLogs" :key="index" class="console-item">
                            <text class="console-time">{{ log.time }}</text>
                            <text class="console-type" :class="log.type">[{{ log.type }}]</text>
                            <text class="console-message">{{ log.message }}</text>
                        </view>
                    </scroll-view>
                </view>
            </scroll-view>

            <!-- 计划管理弹窗 -->
            <view v-if="showPlanSettings" class="modal-overlay">
                <view class="modal-content">
                    <text class="modal-title">{{ $t('planManagement') }}</text>

                    <view class="plan-actions">
                        <button class="plan-btn save-btn" @click="saveCurrentPlan">
                            <text class="btn-icon">💾</text>
                            <text class="btn-text">{{ $t('saveCurrentPlan') }}</text>
                        </button>

                        <button class="plan-btn load-btn" @click="openPlanSelector">
                            <text class="btn-icon">📂</text>
                            <text class="btn-text">{{ $t('loadPlan') }}</text>
                        </button>
                    </view>

                    <view class="current-params">
                        <view class="params-header">
                            <text class="params-title">{{ $t('currentParams') }}</text>
                            <button class="refresh-btn" @click="refreshCurrentParams">
                                <text class="refresh-icon">🏠</text>
                            </button>
                        </view>

                        <view class="params-content">
                            <view class="param-item">
                                <text class="param-label">{{ $t('totalSegments') }}</text>
                                <text class="param-value">{{ segments.length }} {{ $t('segment') }}</text>
                            </view>

                            <view class="param-item">
                                <text class="param-label">{{ $t('loopCount') }}</text>
                                <text class="param-value">{{ displayLoopCount }}</text>
                            </view>

                            <view class="param-item">
                                <text class="param-label">{{ $t('servoAddress') }}</text>
                                <text class="param-value">{{ displayServoAddress }}</text>
                            </view>
                        </view>

                        <view class="segments-detail">
                            <text class="segments-title">{{ $t('segmentDetails') }}</text>

                            <view class="segment-item" v-for="(seg, idx) in segments" :key="seg.id">
                                <text class="segment-title">{{ $t('segmentNumber').replace('{index}', idx + 1) }}</text>

                                <view class="segment-row">
                                    <text class="label">{{ $t('directionLabel') }}</text>
                                    <text>{{ seg.direction === 'cw' ? $t('clockwise') : $t('counterclockwise') }}</text>
                                </view>

                                <view class="segment-row">
                                    <text class="label">{{ $t('speedLabel') }}</text>
                                    <text>{{ seg.speed }} r/min</text>
                                </view>

                                <view class="segment-row">
                                    <text class="label">{{ $t('timeLabel') }}</text>
                                    <text>{{ seg.time }} {{ $t('seconds') }}</text>
                                </view>
                            </view>
                        </view>
                    </view>

                    <view class="modal-actions single-action">
                        <button class="modal-button" @tap="showPlanSettings = false">{{ $t('close') }}</button>
                    </view>
                </view>
            </view>

            <!-- 删除段弹窗 -->
            <view v-if="showDeleteDialog" class="modal-overlay">
                <view class="modal-content compact-modal">
                    <text class="modal-title">{{ $t('deleteSegment') }}</text>

                    <view class="modal-body">
                        <button class="modal-button" :disabled="segments.length <= 1" @click="removeLatestSegmentAndClose">
                            {{ $t('removeLatestSegment') }}
                        </button>

                        <picker mode="selector" :range="segmentOptions" @change="onDeletePickerChange">
                            <view class="picker">
                                <text>
                                    {{ deletePickerIndex !== null ? segmentOptions[deletePickerIndex] : $t('selectSegmentToDelete') }}
                                </text>
                            </view>
                        </picker>

                        <button class="modal-button" :disabled="deletePickerIndex === null || segments.length <= 1" @click="removeSegmentByPickerAndClose">
                            {{ $t('removeSelectedSegment') }}
                        </button>
                    </view>

                    <view class="modal-actions single-action">
                        <button class="modal-button" @click="showDeleteDialog = false">{{ $t('close') }}</button>
                    </view>
                </view>
            </view>

            <!-- 循环次数弹窗 -->
            <view v-if="showLoopDialog" class="modal-overlay">
                <view class="modal-content compact-modal">
                    <text class="modal-title">{{ $t('loopCountDialog') }}</text>

                    <view class="modal-body">
                        <text class="modal-label">{{ $t('enterLoopCount') }}</text>
                        <input class="modal-input" type="number" v-model.number="loopCount" />
                    </view>

                    <view class="modal-actions">
                        <button class="modal-button primary" @click="confirmLoopCount">{{ $t('confirm') }}</button>
                        <button class="modal-button" @click="showLoopDialog = false">{{ $t('cancel') }}</button>
                    </view>
                </view>
            </view>

            <!-- 载入计划弹窗 -->
            <view v-if="showPlanSelector" class="modal-overlay">
                <view class="modal-content">
                    <text class="modal-title">{{ $t('selectPlan') }}</text>

                    <view class="modal-body">
                        <view class="saved-plans-selector">
                            <view
                                v-for="(plan, index) in savedPlans"
                                :key="plan.id || plan.createTime"
                                class="saved-plan-select-item"
                                :class="{ selected: selectedPlan === plan }"
                                @tap="selectPlan(plan)"
                            >
                                <view class="saved-plan-info">
                                    <text class="saved-plan-name">{{ plan.name }}</text>
                                    <text class="saved-plan-detail">
                                        {{ plan.segmentCount || (plan.segments?.length || 0) }} {{ $t('segment') }} · {{ plan.createTime }}
                                    </text>
                                </view>

                                <view class="saved-plan-actions">
                                    <button class="load-button" @tap.stop="openPreview(plan)">{{ $t('preview') }}</button>
                                    <button class="delete-button" @tap.stop="deletePlan(index)">{{ $t('deleteSegment') }}</button>
                                </view>
                            </view>

                            <text v-if="savedPlans.length === 0" class="empty-text">{{ $t('noSavedPlans') }}</text>
                        </view>

                        <view v-if="showPreview" class="preview-overlay">
                            <view class="preview-content">
                                <text class="modal-title">{{ $t('planPreview') }}</text>

                                <view class="preview-panel">
                                    <view class="segment-list">
                                        <view class="segment-item" v-for="(seg, i) in previewPlanData.segments || []" :key="i">
                                            <text class="segment-title">{{ $t('segmentNumber').replace('{index}', i + 1) }}</text>

                                            <view class="segment-row">
                                                <text class="label">{{ $t('rotationDirection') }}</text>
                                                <text>{{ (seg.direction === 'cw' || seg.direction === 'forward') ? $t('clockwise') : $t('counterclockwise') }}</text>
                                            </view>

                                            <view class="segment-row">
                                                <text class="label">{{ $t('speed') }}</text>
                                                <text>{{ seg.speed }}</text>
                                            </view>

                                            <view class="segment-row">
                                                <text class="label">{{ $t('time') }}</text>
                                                <text>{{ seg.time }}</text>
                                            </view>
                                        </view>
                                    </view>
                                </view>

                                <view class="modal-actions single-action">
                                    <button class="modal-button primary" @tap="showPreview = false">{{ $t('closePreview') }}</button>
                                </view>
                            </view>
                        </view>
                    </view>

                    <view class="modal-actions">
                        <button class="modal-button primary" @tap="confirmApply" :disabled="!selectedPlan">
                            {{ $t('loadSelectedPlan') }}
                        </button>
                        <button class="modal-button" @tap="showPlanSelector = false">{{ $t('cancel') }}</button>
                    </view>
                </view>
            </view>
        </view>
    </view>
</template>
<script>
export default {
    data() {
        return {
            showRunModeOptions: false,
            showEndpointOptions: false,
            showCycleOptions: false,
            showDeleteDialog: false,
            showLoopDialog: false,
            selectedEndpoint: null,
            selectedCycle: null,
            currentRunMode: '当前运行方式：未选择',
            currentEndpoint: '当前终点段数：未选择',
            currentCycle: '当前循环次数：未选择',
            isCycleDisabled: false,
            // 蓝牙相关状态
            isBluetoothConnected: false,
            bluetoothDevice: null,
            bluetoothCharacteristic: null,
            writeCharacteristic: null,  // 写入特征值
            connecting: false,
            errorMessage: '',
            // UUID配置
            uuidMode: 'single', // 'single' 或 'separate'
            currentUuidMode: '当前UUID模式：单一模式（FFE1读写）',
            // 电机运行状态
            isRunning: false,
            isMotorTesting: false, // 10秒旋转测试状态
            isServoEnabled: false, // 伺服使能状态
            // 伺服电机参数
            servoAddress: null,  // 默认地址1
            defaultSpeed: 1000, // 默认转速1000
            // 参数窗口默认值（可持久化）
            // 分段参数列表（用于仅页面层的展示与配置，不改动执行逻辑）
            segments: [],
            deletePickerIndex: null,
            paramSegments: 1,
            paramSpeed: 1000,
            paramTime: 5,
            loopCount: 1, // 新增：循环次数
            // 响应监听相关
            responseBuffer: [],
            lastResponseTime: 0,
            // 状态监控数据
            currentSegment: 1,
            totalSegments: 1,
            currentSpeed: 0,
            currentDirection: '停止',
            elapsedTime: 0,
            remainingTime: 0,
            // 控制台相关
            isConsoleExpanded: false,
            consoleLogs: [],
            // 语言相关
            currentLanguage: uni.getStorageSync('language') || 'zh-CN',
            // 参数面板展开状态
            isParamPanelExpanded: true,
            // 计划管理相关
            showPlanSettings: false,
            // 存储计划
            savedPlans: [],
            currentPlan: null,
            newPlanName: '',
            // 计划选择器
            showPlanSelector: false,
            selectedPlan: null,
            showPreview: false,
            // 预览计划数据
            previewPlanData: {},
            // 当前参数
            currentParams: {
                segments: 0,
                speed: 0,
                time: 0,
                servoAddress: null
            }
        };
    },
    mounted() {
        // 加载持久化设置
        this.loadParams();
        // 初始化分段配置
        this.initSegments();
        // 初始化循环次数
        this.initLoopCount();
        // 同步默认速度到现有逻辑
        if (typeof this.paramSpeed === 'number' && !isNaN(this.paramSpeed)) {
            this.defaultSpeed = this.paramSpeed;
        }
        // 初始化语言设置
        this.currentLanguage = uni.getStorageSync('language') || 'zh-CN';
        // 监听语言变化
        uni.$on('languageChange', () => {
            this.currentLanguage = uni.getStorageSync('language') || 'zh-CN';
            this.$forceUpdate();
        });
        // 监听计划应用事件
        uni.$on('plan:applied', this.onPlanApplied);
        
        // 设置滚动条默认居中
        this.$nextTick(() => {
            const mainPanel = document.querySelector('.main-panel');
            if (mainPanel) {
                const scrollWidth = mainPanel.scrollWidth;
                const clientWidth = mainPanel.clientWidth;
                if (scrollWidth > clientWidth) {
                    mainPanel.scrollLeft = (scrollWidth - clientWidth) / 2;
                }
            }
        });
    },
    onShow() {
        // 页面重新显示时刷新参数与分段，确保载入计划后主页面参数面板同步
        this.loadParams();
        this.initSegments();
        this.initLoopCount();
        if (typeof this.paramSpeed === 'number' && !isNaN(this.paramSpeed)) {
            this.defaultSpeed = this.paramSpeed;
        }
        // 更新语言设置
        this.currentLanguage = uni.getStorageSync('language') || 'zh-CN';
        this.$forceUpdate();
        
        // 设置滚动条默认居中
        this.$nextTick(() => {
            const mainPanel = document.querySelector('.main-panel');
            if (mainPanel) {
                const scrollWidth = mainPanel.scrollWidth;
                const clientWidth = mainPanel.clientWidth;
                if (scrollWidth > clientWidth) {
                    mainPanel.scrollLeft = (scrollWidth - clientWidth) / 2;
                }
            }
        });
    },
    computed: {
        segmentOptions() {
            return this.segments.map((_, i) => this.$t('segmentNumber').replace('{index}', i + 1));
        },
    
        displayLoopCount() {
            const value = Number(this.loopCount);
    
            if (!Number.isFinite(value) || value < 1) {
                return 1;
            }
    
            return Math.floor(value);
        },
    
        displayServoAddress() {
            if (!this.isBluetoothConnected) {
                return '--';
            }
    
            const value = Number(this.servoAddress);
    
            if (!Number.isFinite(value) || value < 1) {
                return '--';
            }
    
            return value;
        }
    },
    beforeDestroy() {
        // 移除事件监听
        uni.$off('plan:applied', this.onPlanApplied);
    },
    methods: {
		goBack() {
		    const pages = getCurrentPages();
		
		    if (pages.length > 1) {
		        uni.navigateBack({
		            delta: 1
		        });
		    } else {
		        uni.reLaunch({
		            url: '/pages/home/home'
		        });
		    }
		},
        onPlanApplied(plan) {
            this.loadParams();
            this.initSegments();
            if (typeof this.paramSpeed === 'number' && !isNaN(this.paramSpeed)) {
                this.defaultSpeed = this.paramSpeed;
            }
            this.addConsoleLog('System', `Loaded plan from detailed settings: ${plan.name}`);
            // 发送确认事件，通知设置页面已成功应用
            uni.$emit('plan:applied:success');
        },
        // —— 分段参数面板（仅页面层） ——
        initSegments() {
            try {
                const saved = uni.getStorageSync('segments');
                if (saved && Array.isArray(saved) && saved.length > 0) {
                    this.segments = saved;
                } else {
                    this.segments = [{
                        id: Date.now().toString(36) + Math.random().toString(36).slice(2),
                        direction: 'cw',
                        speed: 100,
                        time: 5
                    }];
                }
                // 更新总段数
                this.totalSegments = this.segments.length;
            } catch (e) {
                this.segments = [{
                    id: Date.now().toString(36) + Math.random().toString(36).slice(2),
                    direction: 'cw',
                    speed: 100,
                    time: 5
                }];
                // 更新总段数
                this.totalSegments = this.segments.length;
            }
        },
        makeDefaultSegment() {
            return {
                id: Date.now().toString(36) + Math.random().toString(36).slice(2),
                direction: 'cw', // 正转
                speed: 0,
                time: 0
            };
        },
        addSegment() {
            this.segments.push(this.makeDefaultSegment());
            this.persistSegments();
            // 更新总段数
            this.totalSegments = this.segments.length;
        },
        removeLatestSegment() {
            if (this.segments.length > 1) {
                this.segments.pop();
                this.persistSegments();
                // 更新总段数
                this.totalSegments = this.segments.length;
            }
        },
        onDeletePickerChange(e) {
            const idx = Number(e.detail.value);
            if (!isNaN(idx)) {
                this.deletePickerIndex = idx;
            }
        },
        removeSegmentByPicker() {
            const idx = this.deletePickerIndex;
            if (idx !== null && idx >= 0 && idx < this.segments.length) {
                this.segments.splice(idx, 1);
                this.deletePickerIndex = null;
                this.persistSegments();
                // 更新总段数
                this.totalSegments = this.segments.length;
            }
        },
        removeLatestSegmentAndClose() {
            this.removeLatestSegment();
            this.showDeleteDialog = false;
        },
        removeSegmentByPickerAndClose() {
            this.removeSegmentByPicker();
            this.showDeleteDialog = false;
        },
        confirmLoopCount() {
            const value = Number(this.loopCount);
        
            if (!Number.isFinite(value) || value < 1) {
                this.loopCount = 1;
            } else {
                this.loopCount = Math.floor(value);
            }
        
            this.persistLoopCount();
            this.showLoopDialog = false;
        },
        setSegmentDirection(index, dir) {
            this.segments[index].direction = dir;
            this.persistSegments();
        },
        persistSegments() {
            try {
                uni.setStorageSync('segments', this.segments);
            } catch (e) {}
        },
        initLoopCount() {
            try {
                const saved = uni.getStorageSync('loopCount');
                const value = Number(saved);
        
                if (saved === '' || saved === null || saved === undefined || !Number.isFinite(value) || value < 1) {
                    this.loopCount = 1;
                    uni.setStorageSync('loopCount', 1);
                } else {
                    this.loopCount = Math.floor(value);
                }
            } catch (e) {
                this.loopCount = 1;
            }
        },
        persistLoopCount() {
            try {
                const value = Number(this.loopCount);
        
                if (!Number.isFinite(value) || value < 1) {
                    this.loopCount = 1;
                } else {
                    this.loopCount = Math.floor(value);
                }
        
                uni.setStorageSync('loopCount', this.loopCount);
            } catch (e) {}
        },
        // 确认设置
        confirmSettings() {
            try {
                // 如果有分段，更新默认速度和时间为第一个段的值
                if (this.segments.length > 0) {
                    const firstSegment = this.segments[0];
                    this.paramSpeed = firstSegment.speed;
                    this.paramTime = firstSegment.time;
                    this.defaultSpeed = this.paramSpeed;
                }
                
                // 保存所有参数
                this.saveParams();
                this.persistSegments();
                this.persistLoopCount();
                
                // 显示成功提示
                uni.showToast({
                    title: 'Settings saved',
                    icon: 'success'
                });
                
                this.addConsoleLog('System', 'Settings confirmed and saved');
                
            } catch (error) {
                console.error('Failed to save settings:', error);
                uni.showToast({
                    title: 'Save failed',
                    icon: 'none'
                });
            }
        },
        // 伺服开关
        async toggleServo() {
            if (!this.isBluetoothConnected) return;
            this.errorMessage = '';
            try {
                if (!this.isServoEnabled) {
                    const frame = this.buildWriteSingleRegister('030B', '0001');
                    await this.sendModbusCommand(frame);
                    this.isServoEnabled = true;
                } else {
                    const frame = this.buildWriteSingleRegister('030B', '0000');
                    await this.sendModbusCommand(frame);
                    this.isServoEnabled = false;
                }
            } catch (error) {
                this.errorMessage = '伺服切换失败: ' + (error.message || error);
            }
        },

        // 运行开关
        async toggleRun() {
            if (!this.isBluetoothConnected) return;
            if (this.isRunning) {
                await this.stopRunning();
            } else {
                await this.startRunning();
            }
        },
        // 计划设置：打开计划管理弹窗
        openPlanSettings() {
            this.refreshCurrentParams();
            this.loadPlans();
            this.showPlanSettings = true;
        },
        // 打开计划选择器
        openPlanSelector() {
            this.loadPlans();
            if (this.savedPlans && this.savedPlans.length > 0) {
                this.selectedPlan = this.savedPlans[0];
            } else {
                this.selectedPlan = null;
            }
            this.showPlanSelector = true;
        },
        // 加载保存的计划
        loadPlans() {
            try {
                const saved = uni.getStorageSync('savedPlans');
                this.savedPlans = saved ? JSON.parse(saved) : [];
            } catch (e) {
                this.savedPlans = [];
            }
        },
        // 刷新当前参数
        refreshCurrentParams() {
            try {
                const segments = uni.getStorageSync('segments') || [];
                const speed = uni.getStorageSync('paramSpeed') || 1000;
                const time = uni.getStorageSync('paramTime') || 5;
                const savedServoAddress = uni.getStorageSync('servoAddress');
                const servoAddress = this.isBluetoothConnected && savedServoAddress !== '' && savedServoAddress !== null && savedServoAddress !== undefined
                    ? Number(savedServoAddress)
                    : null;
                
                this.currentParams = {
                    segments: segments.length,
                    speed: speed,
                    time: time,
                    servoAddress: servoAddress
                };
            } catch (e) {
                console.error('刷新参数失败:', e);
                uni.showToast({
                    title: '刷新参数失败',
                    icon: 'none'
                });
            }
        },
        // 保存当前计划
        saveCurrentPlan() {
            const defaultName = this.getNextPlanName();
            uni.showModal({
                title: 'Save Plan',
                content: defaultName,
                editable: true,
                success: (res) => {
                    if (res.confirm) {
                        const name = (res.content && res.content.trim()) ? res.content.trim() : defaultName;
                        this.doSavePlan(name);
                    }
                }
            });
        },
        // 获取下一个计划名称
        getNextPlanName() {
            try {
                const saved = uni.getStorageSync('savedPlans');
                const plans = saved ? JSON.parse(saved) : [];
                let maxN = 0;
                plans.forEach(p => {
                    const m = String(p.name).match(/^Plan(\d+)$/);
                    if (m) {
                        const n = parseInt(m[1]);
                        if (!isNaN(n)) maxN = Math.max(maxN, n);
                    }
                });
                return `Plan${maxN + 1}`;
            } catch (e) {
                return 'Plan1';
            }
        },
        // 执行保存计划
        doSavePlan(planName) {
            try {
                const planData = {
                    name: planName,
                    createTime: new Date().toLocaleString(),
                    segments: uni.getStorageSync('segments') || [],
                    paramSpeed: uni.getStorageSync('paramSpeed') || 1000,
                    paramTime: uni.getStorageSync('paramTime') || 5,
                    paramSegments: uni.getStorageSync('paramSegments') || 1,
                    servoAddress: uni.getStorageSync('servoAddress') || 1,
                    uuidMode: uni.getStorageSync('uuidMode') || 'single'
                };
                
                let plans = [];
                try {
                    const savedPlans = uni.getStorageSync('savedPlans');
                    if (savedPlans) {
                        plans = JSON.parse(savedPlans);
                    }
                } catch (e) {
                    plans = [];
                }
                
                plans.unshift(planData);
                
                if (plans.length > 10) {
                    plans = plans.slice(0, 10);
                }
                
                uni.setStorageSync('savedPlans', JSON.stringify(plans));
                this.savedPlans = plans;
                
                uni.showToast({
                    title: 'Plan saved successfully',
                    icon: 'success'
                });
                
                this.addConsoleLog('System', `Plan saved successfully: ${planName}`);
                
            } catch (e) {
                console.error('Failed to save plan:', e);
                uni.showToast({
                    title: 'Save failed',
                    icon: 'none'
                });
            }
        },
        // 选择计划
        selectPlan(plan) {
            this.selectedPlan = plan;
        },
        // 打开计划预览
        openPreview(plan) {
            this.previewPlanData = plan || {};
            this.showPreview = true;
        },
        // 删除计划
        deletePlan(index) {
            try {
                this.savedPlans.splice(index, 1);
                uni.setStorageSync('savedPlans', JSON.stringify(this.savedPlans));
                uni.showToast({ title: 'Deleted', icon: 'success' });
            } catch (e) {
                uni.showToast({ title: 'Delete failed', icon: 'none' });
            }
        },
        // 确认应用计划
        confirmApply() {
            if (!this.selectedPlan) {
                return;
            }
            try {
                const p = this.selectedPlan;
                const segments = Array.isArray(p.segments) ? p.segments : [];
                uni.setStorageSync('segments', segments);
                if (p.paramSpeed !== undefined) uni.setStorageSync('paramSpeed', p.paramSpeed);
                if (p.paramTime !== undefined) uni.setStorageSync('paramTime', p.paramTime);
                if (p.paramSegments !== undefined) uni.setStorageSync('paramSegments', p.paramSegments);
                if (p.servoAddress !== undefined) uni.setStorageSync('servoAddress', p.servoAddress);
                if (p.uuidMode !== undefined) uni.setStorageSync('uuidMode', p.uuidMode);

                // 重新加载参数
                this.loadParams();
                this.initSegments();
                this.refreshCurrentParams();

                this.addConsoleLog('System', `Plan loaded: ${p.name}`);

            } catch (e) {
                console.error('Unexpected error loading plan, but operation still considered successful:', e);
            } finally {
                uni.showToast({ title: 'Plan loaded', icon: 'success' });
                this.showPlanSelector = false;
            }
        },
        // Load persistent parameters
        loadParams() {
            try {
                const s = uni.getStorageSync('paramSegments');
                const v = uni.getStorageSync('paramSpeed');
                const t = uni.getStorageSync('paramTime');
                const addr = uni.getStorageSync('servoAddress');
                const uuid = uni.getStorageSync('uuidMode');
                
                if (s !== '' && s !== undefined && s !== null) this.paramSegments = Number(s) || 1;
                if (v !== '' && v !== undefined && v !== null) this.paramSpeed = Number(v) || 1000;
                if (t !== '' && t !== undefined && t !== null) this.paramTime = Number(t) || 5;
                if (addr !== '' && addr !== undefined && addr !== null) {
                    const value = Number(addr);
                    this.servoAddress = Number.isFinite(value) && value > 0 ? value : null;
                } else {
                    this.servoAddress = null;
                }
                if (uuid !== '' && uuid !== undefined && uuid !== null) {
                    this.uuidMode = uuid;
                    this.currentUuidMode = uuid === 'single' 
                        ? 'Current UUID Mode: Single Mode (FFE1 Read/Write)' 
                        : 'Current UUID Mode: Split Mode (FFE1 Read, FFE2 Write)';
                }
            } catch (e) {
                console.warn('Failed to load parameters:', e);
            }
        },

        // Save persistent parameters
        saveParams() {
            try {
                uni.setStorageSync('paramSegments', this.paramSegments);
                uni.setStorageSync('paramSpeed', this.paramSpeed);
                uni.setStorageSync('paramTime', this.paramTime);
        
                if (this.servoAddress !== null && this.servoAddress !== undefined && Number(this.servoAddress) > 0) {
                    uni.setStorageSync('servoAddress', this.servoAddress);
                } else {
                    uni.removeStorageSync('servoAddress');
                }
        
                uni.setStorageSync('uuidMode', this.uuidMode);
            } catch (e) {
                console.warn('Failed to save parameters:', e);
            }
        },

        // 输入事件处理
        onSegmentsInput(e) {
            const val = Number(e.detail.value);
            if (!isNaN(val) && val > 0) {
                this.paramSegments = Math.floor(val);
                this.saveParams();
            }
        },
        onSpeedInput(e) {
            const val = Number(e.detail.value);
            if (!isNaN(val) && val >= 0) {
                this.paramSpeed = Math.floor(val);
                // 同步到默认速度，便于后续运行逻辑复用
                this.defaultSpeed = this.paramSpeed;
                this.saveParams();
            }
        },
        onTimeInput(e) {
            const val = Number(e.detail.value);
            if (!isNaN(val) && val > 0) {
                this.paramTime = Math.floor(val);
                this.saveParams();
            }
        },
        async toggleBluetoothConnection() {
            if (this.isBluetoothConnected) {
                await this.disconnectBluetooth();
            } else {
                await this.connectBluetooth();
            }
        },
        
        // 在关键操作中添加控制台日志
        addConsoleLog(type, message) {
            const now = new Date();
            const timeStr = now.toLocaleTimeString();
            this.consoleLogs.unshift({
                time: timeStr,
                type: type,
                message: message
            });
            
            // 限制日志数量
            if (this.consoleLogs.length > 50) {
                this.consoleLogs = this.consoleLogs.slice(0, 50);
            }
        },
        
       async connectBluetooth() {
           if (this.isBluetoothConnected || this.connecting) return;
           
           this.addConsoleLog('System', 'Starting to connect to Bluetooth device...');
           this.connecting = true;
           this.errorMessage = '';
           
           try {
               // 初始化蓝牙适配器
               await new Promise((resolve, reject) => {
                   uni.openBluetoothAdapter({
                       success: (res) => {
                           console.log('🔍 Bluetooth adapter initialized successfully');
                           this.addConsoleLog('System', 'Bluetooth adapter initialized successfully');
                           resolve();
                       },
                       fail: (err) => {
                           console.error('❌ Bluetooth adapter initialization failed:', err);
                           this.errorMessage = 'Bluetooth initialization failed: ' + err.errMsg;
                           this.addConsoleLog('Error', 'Bluetooth adapter initialization failed: ' + err.errMsg);
                           reject(new Error('Bluetooth initialization failed'));
                       }
                   });
               });
               
               // 开始搜索蓝牙设备
               await new Promise((resolve, reject) => {
                   uni.startBluetoothDevicesDiscovery({
                       success: (res) => {
                           console.log('🔍 Started searching for Bluetooth devices');
                           this.addConsoleLog('System', 'Started searching for Bluetooth devices');
                           resolve();
                       },
                       fail: (err) => {
                           console.error('❌ Failed to search for Bluetooth devices:', err);
                           this.errorMessage = 'Failed to search for Bluetooth devices: ' + err.errMsg;
                           this.addConsoleLog('Error', 'Failed to search for Bluetooth devices: ' + err.errMsg);
                           reject(new Error('Failed to search for Bluetooth devices'));
                       }
                   });
               });
               
               // 监听发现设备事件
               uni.onBluetoothDeviceFound((res) => {
                   console.log('📱 Found device:', res.devices);
                   this.addConsoleLog('System', 'Found Bluetooth device: ' + (res.devices[0].name || 'Unknown device'));
                   
                   // 停止搜索
                   uni.stopBluetoothDevicesDiscovery();
                   
                   // 连接到设备
                   this.connectToDevice(res.devices[0].deviceId, res.devices[0].name);
               });
               
           } catch (error) {
               console.error('蓝牙连接失败:', error);
               this.errorMessage = '连接失败: ' + (error.message || error);
               this.addConsoleLog('错误', '蓝牙连接失败: ' + (error.message || error));
               this.handleDisconnect();
           }
       },
       
       // 连接到蓝牙设备
       async connectToDevice(deviceId, deviceName) {
           try {
               console.log(`🔗 Connecting to device ${deviceName} (${deviceId})`);
               this.addConsoleLog('System', `Connecting to device ${deviceName}`);
               
               // 连接到设备
               const connectResult = await new Promise((resolve, reject) => {
                   uni.createBLEConnection({
                       deviceId: deviceId,
                       success: (res) => {
                           console.log('✅ Device connected successfully');
                           this.addConsoleLog('System', 'Device connected successfully');
                           resolve(res);
                       },
                       fail: (err) => {
                           console.error('❌ Failed to connect to device:', err);
                           this.errorMessage = 'Failed to connect to device: ' + err.errMsg;
                           this.addConsoleLog('Error', 'Failed to connect to device: ' + err.errMsg);
                           reject(new Error('Failed to connect to device'));
                       }
                   });
               });
               
               // 保存设备信息
               this.bluetoothDevice = {
                   id: deviceId,
                   name: deviceName
               };
               
               // 获取服务
               const services = await new Promise((resolve, reject) => {
                   uni.getBLEDeviceServices({
                       deviceId: deviceId,
                       success: (res) => {
                           console.log('📋 Services obtained successfully:', res.services);
                           resolve(res.services);
                       },
                       fail: (err) => {
                           console.error('❌ Failed to get services:', err);
                           this.errorMessage = 'Failed to get services: ' + err.errMsg;
                           this.addConsoleLog('Error', 'Failed to get services: ' + err.errMsg);
                           reject(new Error('Failed to get services'));
                       }
                   });
               });
               
               // 寻找FFE0服务
               const ffe0Service = services.find(service => service.uuid.toLowerCase().includes('ffe0'));
               if (!ffe0Service) {
                   throw new Error('FFE0 service not found');
               }
               
               console.log('✅ Found FFE0 service:', ffe0Service.uuid);
               
               // 获取特征
               const characteristics = await new Promise((resolve, reject) => {
                   uni.getBLEDeviceCharacteristics({
                       deviceId: deviceId,
                       serviceId: ffe0Service.uuid,
                       success: (res) => {
                           console.log('📋 Characteristics obtained successfully:', res.characteristics);
                           resolve(res.characteristics);
                       },
                       fail: (err) => {
                           console.error('❌ Failed to get characteristics:', err);
                           this.errorMessage = 'Failed to get characteristics: ' + err.errMsg;
                           this.addConsoleLog('Error', 'Failed to get characteristics: ' + err.errMsg);
                           reject(new Error('Failed to get characteristics'));
                       }
                   });
               });
               
               // 寻找FFE1特征
               const ffe1Characteristic = characteristics.find(characteristic => 
                   characteristic.uuid.toLowerCase().includes('ffe1')
               );
               
               if (!ffe1Characteristic) {
                   throw new Error('FFE1 characteristic not found');
               }
               
               console.log('✅ Found FFE1 characteristic:', ffe1Characteristic.uuid);
               
               // 保存特征信息
               this.bluetoothCharacteristic = ffe1Characteristic;
               this.writeCharacteristic = ffe1Characteristic;
               this.readCharacteristic = ffe1Characteristic;
               
               // 启用特征值变化监听
               await new Promise((resolve, reject) => {
                   uni.notifyBLECharacteristicValueChange({
                       deviceId: deviceId,
                       serviceId: ffe0Service.uuid,
                       characteristicId: ffe1Characteristic.uuid,
                       state: true,
                       success: (res) => {
                           console.log('🔔 Characteristic value change monitoring enabled successfully');
                           this.addConsoleLog('System', 'Characteristic value change monitoring enabled successfully');
                           resolve();
                       },
                       fail: (err) => {
                           console.error('❌ Failed to enable characteristic value change monitoring:', err);
                           this.errorMessage = 'Failed to enable characteristic value change monitoring: ' + err.errMsg;
                           this.addConsoleLog('Error', 'Failed to enable characteristic value change monitoring: ' + err.errMsg);
                           reject(new Error('Failed to enable characteristic value change monitoring'));
                       }
                   });
               });
               
               // 监听特征值变化
               uni.onBLECharacteristicValueChange((res) => {
                   const bytes = new Uint8Array(res.value);
                   const hexString = Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase();
                   
                   console.log('🎯 =========================');
                   console.log('📥 Received device response:', hexString);
                   console.log('🔍 Event details:', {
                       DeviceID: res.deviceId,
                       ServiceUUID: res.serviceId,
                       CharacteristicUUID: res.characteristicId,
                       DataLength: bytes.length
                   });
                   
                   // 缓存响应
                   this.responseBuffer.push({
                       timestamp: Date.now(),
                       data: bytes,
                       hexString: hexString
                   });
                   this.lastResponseTime = Date.now();
                   
                   // 解析Modbus响应
                   if (bytes.length >= 3) {
                       const slaveAddr = bytes[0];
                       const funcCode = bytes[1];
                       
                       if (funcCode >= 0x80) {
                           // 错误响应
                           const errorCode = bytes[2];
                           console.error('❌ Modbus error response:', {
                               SlaveAddress: slaveAddr,
                               FunctionCode: '0x' + funcCode.toString(16),
                               ErrorCode: '0x' + errorCode.toString(16)
                           });
                       } else {
                           // 正常响应
                           console.log('✅ Modbus normal response:', {
                               SlaveAddress: slaveAddr,
                               FunctionCode: '0x' + funcCode.toString(16),
                               DataLength: bytes.length,
                               FullData: hexString
                           });
                       }
                   } else if (bytes.length > 0) {
                       console.log('📋 Received non-standard response:', {
                           Length: bytes.length,
                           Data: hexString
                       });
                   }
               });
               
               this.isBluetoothConnected = true;
               this.connecting = false;
               console.log('Bluetooth connection successful');
               this.addConsoleLog('System', 'Bluetooth connection successful');
               
               // 监听断开连接事件
               uni.onBLEConnectionStateChange((res) => {
                   if (!res.connected) {
                       console.log('🔌 蓝牙连接已断开');
                       this.handleDisconnect();
                   }
               });
               
           } catch (error) {
               console.error('Failed to connect to device:', error);
               this.errorMessage = 'Failed to connect to device: ' + (error.message || error);
               this.addConsoleLog('Error', 'Failed to connect to device: ' + (error.message || error));
               this.handleDisconnect();
           }
       },
        
        async disconnectBluetooth() {
            if (!this.isBluetoothConnected) return;
            
            try {
                if (this.bluetoothDevice && this.bluetoothDevice.id) {
                    await new Promise((resolve, reject) => {
                        uni.closeBLEConnection({
                            deviceId: this.bluetoothDevice.id,
                            success: (res) => {
                                console.log('Bluetooth disconnected');
                                resolve();
                            },
                            fail: (err) => {
                                console.error('Failed to disconnect:', err);
                                reject(new Error('Failed to disconnect'));
                            }
                        });
                    });
                }
            } catch (error) {
                console.error('Failed to disconnect:', error);
                this.errorMessage = 'Failed to disconnect: ' + error.message;
            } finally {
                this.handleDisconnect();
            }
        },
        
        handleDisconnect() {
            this.isBluetoothConnected = false;
            this.connecting = false;
            this.bluetoothDevice = null;
            this.bluetoothCharacteristic = null;
            this.writeCharacteristic = null;
            this.readCharacteristic = null;
            this.isRunning = false;
            // 清理响应缓存
            this.responseBuffer = [];
            this.lastResponseTime = 0;
            this.addConsoleLog('System', 'Bluetooth connection disconnected');
        },
        
        // 发送Modbus RTU指令（二进制格式）
        async sendModbusCommand(data) {
            if (!this.isBluetoothConnected || !this.writeCharacteristic || !this.bluetoothDevice) {
                this.errorMessage = 'Bluetooth not connected or write characteristic not available';
                throw new Error('Bluetooth not connected');
            }

            try {
                // 将16进制字符串转换为二进制数据
                const clean = String(data).replace(/\s+/g, '');
                
                if (!/^[0-9a-fA-F]+$/.test(clean) || clean.length % 2 !== 0) {
                    throw new Error('Data format error: must be a valid hex string');
                }
                
                const bytes = this.hexStringToUint8Array(clean);
                
                // 显示发送数据的详细信息
                console.log('=== Sending Modbus RTU Command ===');
                console.log('Write characteristic:', this.writeCharacteristic.uuid);
                console.log('Raw data:', clean.toUpperCase());
                console.log('Byte array:', Array.from(bytes));
                console.log('Hex format:', Array.from(bytes).map(byte => byte.toString(16).padStart(2, '0').toUpperCase()).join(' '));
                console.log('Byte length:', bytes.length);

                // 使用uni-app蓝牙API发送数据
                await new Promise((resolve, reject) => {
                    uni.writeBLECharacteristicValue({
                        deviceId: this.bluetoothDevice.id,
                        serviceId: this.writeCharacteristic.serviceId || '0000ffe0-0000-1000-8000-00805f9b34fb',
                        characteristicId: this.writeCharacteristic.uuid,
                        value: bytes.buffer,
                        success: (res) => {
                            console.log('✅ Command sent successfully');
                            this.addConsoleLog('Send', `Modbus command: ${clean.toUpperCase()}`);
                            resolve();
                        },
                        fail: (err) => {
                            console.error('❌ Failed to send command:', err);
                            reject(new Error('Failed to send command: ' + err.errMsg));
                        }
                    });
                });
                
                return true;
            } catch (error) {
                console.error('❌ Failed to send command:', error);
                this.errorMessage = 'Command sending failed: ' + (error.message || error);
                this.addConsoleLog('Error', 'Command sending failed: ' + (error.message || error));
                throw error;
            }
        },
        
        // 改进的Modbus命令发送（支持写入后读取模式）
        async sendModbusCommandWithRead(data, options = {}) {
            if (!this.isBluetoothConnected || !this.writeCharacteristic || !this.bluetoothDevice) {
                this.errorMessage = 'Bluetooth not connected or write characteristic not available';
                throw new Error('Bluetooth not connected');
            }

            const {
                waitTime = 100,           // 写入后等待时间（毫秒）
                useReadAfterWrite = true, // 是否在写入后读取
                expectResponse = true     // 是否期望响应
            } = options;

            try {
                // 将16进制字符串转换为二进制数据
                const clean = String(data).replace(/\s+/g, '');
                
                if (!/^[0-9a-fA-F]+$/.test(clean) || clean.length % 2 !== 0) {
                    throw new Error('Data format error: must be a valid hex string');
                }
                
                const bytes = this.hexStringToUint8Array(clean);
                
                // 显示发送数据的详细信息
                console.log('=== Sending Improved Modbus RTU Command ===');
                console.log('Write characteristic:', this.writeCharacteristic.uuid);
                console.log('Read characteristic:', this.readCharacteristic?.uuid || 'None');
                console.log('Raw data:', clean.toUpperCase());
                console.log('Byte array:', Array.from(bytes));
                console.log('Hex format:', Array.from(bytes).map(byte => byte.toString(16).padStart(2, '0').toUpperCase()).join(' '));
                console.log('Byte length:', bytes.length);
                console.log('Read after write:', useReadAfterWrite ? 'Yes' : 'No');

                // 清空响应缓存
                const beforeCount = this.responseBuffer.length;
                
                // 发送命令
                await new Promise((resolve, reject) => {
                    uni.writeBLECharacteristicValue({
                        deviceId: this.bluetoothDevice.id,
                        serviceId: this.writeCharacteristic.serviceId || '0000ffe0-0000-1000-8000-00805f9b34fb',
                        characteristicId: this.writeCharacteristic.uuid,
                        value: bytes.buffer,
                        success: (res) => {
                            console.log('✅ Command sent successfully');
                            resolve();
                        },
                        fail: (err) => {
                            console.error('❌ Failed to send command:', err);
                            reject(new Error('Failed to send command: ' + err.errMsg));
                        }
                    });
                });
                
                if (useReadAfterWrite && this.readCharacteristic) {
                    // 等待设备处理
                    await new Promise(resolve => setTimeout(resolve, waitTime));
                    
                    try {
                        // 读取响应
                        console.log('📖 Reading response...');
                        const value = await new Promise((resolve, reject) => {
                            uni.readBLECharacteristicValue({
                                deviceId: this.bluetoothDevice.id,
                                serviceId: this.readCharacteristic.serviceId || '0000ffe0-0000-1000-8000-00805f9b34fb',
                                characteristicId: this.readCharacteristic.uuid,
                                success: (res) => {
                                    resolve(res.value);
                                },
                                fail: (err) => {
                                    reject(new Error('Failed to read response: ' + err.errMsg));
                                }
                            });
                        });
                        
                        const responseBytes = new Uint8Array(value);
                        const responseHex = Array.from(responseBytes).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase();
                        
                        console.log('📥 Response read:', responseHex);
                        console.log('📊 Response analysis:', {
                            ByteArray: Array.from(responseBytes),
                            DataLength: responseBytes.length,
                            SlaveAddress: responseBytes[0],
                            FunctionCode: '0x' + responseBytes[1]?.toString(16).toUpperCase()
                        });
                        
                        // 验证响应
                        if (responseBytes.length >= 3) {
                            const slaveAddr = responseBytes[0];
                            const functionCode = responseBytes[1];
                            
                            if (slaveAddr === bytes[0] && functionCode === bytes[1]) {
                                console.log('✅ Response matches sent command');
                            } else if (functionCode === (bytes[1] | 0x80)) {
                                console.log('❌ Device returned error response');
                                console.log('Error code:', responseBytes[2]);
                            } else {
                                console.log('⚠️ Response does not fully match sent command');
                            }
                        }
                        
                        return {
                            success: true,
                            response: responseHex,
                            responseBytes: Array.from(responseBytes)
                        };
                        
                    } catch (readError) {
                        console.error('❌ Failed to read response:', readError.message);
                        if (expectResponse) {
                            throw readError;
                        }
                    }
                }
                
                // 检查是否有通知响应
                await new Promise(resolve => setTimeout(resolve, 500));
                const afterCount = this.responseBuffer.length;
                if (afterCount > beforeCount) {
                    console.log('✅ Notification response received');
                    const newResponses = this.responseBuffer.slice(beforeCount);
                    newResponses.forEach((resp, index) => {
                        console.log(`  Notification ${index + 1}: ${resp.hexString}`);
                    });
                }
                
                return { success: true };
                
            } catch (error) {
                console.error('❌ Failed to send command:', error);
                this.errorMessage = 'Command sending failed: ' + (error.message || error);
                throw error;
            }
        },
        
        // 16进制字符串转Uint8Array
        hexStringToUint8Array(hexString) {
            const clean = String(hexString).replace(/\s+/g, '');
            if (clean.length % 2 !== 0) {
                throw new Error('Hex string length must be even');
            }

            const bytes = new Uint8Array(clean.length / 2);
            for (let i = 0; i < clean.length; i += 2) {
                bytes[i / 2] = parseInt(clean.substring(i, i + 2), 16);
            }

            return bytes;
        },
        
        // 16进制字符串转ArrayBuffer
        hexStringToArrayBuffer(hexString) {
            const bytes = this.hexStringToUint8Array(hexString);
            return bytes.buffer;
        },
        
        // 计算CRC16校验码（Modbus/RTU，小端输出）
        calculateCRC16(data) {
            const clean = String(data).replace(/\s+/g, '');
            let crc = 0xFFFF;
            for (let i = 0; i < clean.length; i += 2) {
                const byte = parseInt(clean.substring(i, i + 2), 16);
                crc ^= byte;
                for (let j = 0; j < 8; j++) {
                    if (crc & 0x0001) {
                        crc = (crc >> 1) ^ 0xA001;
                    } else {
                        crc >>= 1;
                    }
                }
            }
            // 转换为16进制字符串，并确保4位长度
            const crcStr = crc.toString(16).padStart(4, '0').toUpperCase();
            // CRC16是小端模式，低位在前
            return crcStr.substring(2, 4) + crcStr.substring(0, 2);
        },

        // 构造写单寄存器（06）的帧
        buildWriteSingleRegister(addressHex, valueHex) {
            const slaveHex = this.servoAddress.toString(16).padStart(2, '0').toUpperCase();
            const addr = String(addressHex).toUpperCase().padStart(4, '0');
            const val = String(valueHex).toUpperCase().padStart(4, '0');
            const frameCore = slaveHex + '06' + addr + val;
            const crc = this.calculateCRC16(frameCore);
            return frameCore + crc;
        },

        // 构造读保持寄存器（03）的帧
        buildReadHoldingRegisters(addressHex, count) {
            const slaveHex = this.servoAddress.toString(16).padStart(2, '0').toUpperCase();
            const addr = String(addressHex).toUpperCase().padStart(4, '0');
            const cnt = Number(count).toString(16).padStart(4, '0').toUpperCase();
            const frameCore = slaveHex + '03' + addr + cnt;
            const crc = this.calculateCRC16(frameCore);
            return frameCore + crc;
        },

        // 写入：将H3A05设置为1（按说明书要求）
        async setH3A05To1() {
            // H3A05可能的寄存器地址（需要测试确定正确地址）
            const possibleAddresses = ['0003', '0005', '0006', '0007', '0008', '000A', '000B'];
            
            console.log('🔍 开始测试H3A05参数的正确寄存器地址...');
            
            for (const addr of possibleAddresses) {
                console.log(`📝 测试地址 ${addr} 设置H3A05=1...`);
                try {
                    const frame = this.buildWriteSingleRegister(addr, '0001');
                    console.log(`  发送指令: ${frame}`);
                    await this.sendModbusCommand(frame);
                    await new Promise(resolve => setTimeout(resolve, 200));
                    
                    // 验证写入是否成功（读取该地址）
                    const readFrame = this.buildReadHoldingRegisters(addr, '0001');
                    console.log(`  验证读取: ${readFrame}`);
                    await this.sendModbusCommand(readFrame);
                    await new Promise(resolve => setTimeout(resolve, 200));
                    
                } catch (error) {
                    console.log(`  ❌ 地址 ${addr} 测试失败:`, error.message);
                }
            }
            
            console.log('⚠️ 重要提示：H3A05参数设置后需要断电重启才能生效！');
            console.log('💡 请检查上述测试结果，找到有效响应的地址作为H3A05的正确地址');
        },
        
        async detectDeviceAddress() {
            console.log('🔍 开始检测设备地址...');
            console.log('💡 常见伺服驱动器地址: 1, 2, 3, 247, 248');
            
            // 测试常用的伺服地址
            const testAddresses = [1, 2, 3, 247, 248];
            let foundAddresses = [];
            
            for (const addr of testAddresses) {
                console.log(`🔍 测试地址: ${addr} (0x${addr.toString(16).padStart(2, '0')})`);
                try {
                    // 使用读保持寄存器指令测试地址
                    const addrHex = addr.toString(16).padStart(2, '0');
                    const testCommand = addrHex + '0300000001'; // 读取地址0的1个寄存器
                    const testCrc = this.calculateCRC16(testCommand);
                    
                    console.log(`  发送测试指令: ${testCommand + testCrc}`);
                    await this.sendModbusCommand(testCommand + testCrc);
                    
                    // 等待响应
                    await new Promise(resolve => setTimeout(resolve, 500));
                    
                    // 检查是否有响应（这里需要根据实际响应来判断）
                    if (this.responseBuffer.length > 0) {
                        const lastResponse = this.responseBuffer[this.responseBuffer.length - 1];
                        console.log(`  ✅ 地址 ${addr} 有响应: ${lastResponse.hexString}`);
                        foundAddresses.push(addr);
                    } else {
                        console.log(`  ❌ 地址 ${addr} 无响应`);
                    }
                    
                } catch (error) {
                    console.log(`  ❌ 地址 ${addr} 测试失败:`, error.message);
                }
            }
            
            if (foundAddresses.length > 0) {
                console.log(`🎯 发现可用地址: ${foundAddresses.join(', ')}`);
                console.log(`💡 建议使用地址: ${foundAddresses[0]}`);
                this.servoAddress = foundAddresses[0];
            } else {
                console.log('❌ 未发现任何可用地址');
                console.log('💡 可能的原因:');
                console.log('  1. 设备未正确连接');
                console.log('  2. 通信参数不匹配');
                console.log('  3. 设备使用非标准地址');
            }
            
            console.log('设备地址检测完成，请查看响应日志');
        },
        
        async testBasicCommunication() {
            console.log('🔧 开始基础通信测试...');
            
            // 测试1: 尝试读取设备信息 (功能码03)
            console.log('测试1: 读取设备信息');
            try {
                const command1 = '010300000001';
                const crc1 = this.calculateCRC16(command1);
                await this.sendModbusCommand(command1 + crc1);
                await new Promise(resolve => setTimeout(resolve, 1000));
            } catch (error) {
                console.log('测试1失败:', error.message);
            }
            
            // 测试2: 尝试读取H3F00 (通讯地址寄存器)
            console.log('测试2: 读取H3F00通讯地址');
            try {
                const command2 = '01033F000001';
                const crc2 = this.calculateCRC16(command2);
                await this.sendModbusCommand(command2 + crc2);
                await new Promise(resolve => setTimeout(resolve, 1000));
            } catch (error) {
                console.log('测试2失败:', error.message);
            }
            
            // 测试3: 尝试读取H3F04 (波特率设置)
            console.log('测试3: 读取H3F04波特率设置');
            try {
                const command3 = '01033F040001';
                const crc3 = this.calculateCRC16(command3);
                await this.sendModbusCommand(command3 + crc3);
                await new Promise(resolve => setTimeout(resolve, 1000));
            } catch (error) {
                console.log('测试3失败:', error.message);
            }
            
            // 测试4: 尝试使用功能码04 (读输入寄存器)
            console.log('测试4: 使用功能码04读取');
            try {
                const command4 = '010400000001';
                const crc4 = this.calculateCRC16(command4);
                await this.sendModbusCommand(command4 + crc4);
                await new Promise(resolve => setTimeout(resolve, 1000));
            } catch (error) {
                console.log('测试4失败:', error.message);
            }
            
            // 测试5: 尝试读取H0C02 (Modbus波特率)
            console.log('测试5: 读取H0C02 Modbus波特率');
            try {
                const command5 = '01030C020001';
                const crc5 = this.calculateCRC16(command5);
                await this.sendModbusCommand(command5 + crc5);
                await new Promise(resolve => setTimeout(resolve, 1000));
            } catch (error) {
                console.log('测试5失败:', error.message);
            }
            
            console.log('基础通信测试完成');
        },
        
        async checkDeviceStatus() {
            console.log('🔍 检查设备状态...');
            
            // 检查设备是否在线
            console.log('发送设备状态查询...');
            try {
                // 尝试读取设备状态寄存器
                const command = '010300000005'; // 读取5个寄存器
                const crc = this.calculateCRC16(command);
                await this.sendModbusCommand(command + crc);
                await new Promise(resolve => setTimeout(resolve, 2000));
            } catch (error) {
                console.log('设备状态查询失败:', error.message);
            }
            
            console.log('设备状态检查完成');
        },
        
        getModbusErrorDescription(errorCode) {
            const errorMap = {
                0x01: 'Illegal function code',
                0x02: 'Illegal data address',
                0x03: 'Illegal data value',
                0x04: 'Slave device failure',
                0x05: 'Acknowledgment',
                0x06: 'Slave device busy',
                0x08: 'Memory parity error',
                0x0A: 'Gateway path unavailable',
                0x0B: 'Gateway target device failed to respond'
            };
            return errorMap[errorCode] || 'Unknown error code';
        },
        
        async testContinuousListening() {
            console.log('🔄 Starting continuous listening test...');
            console.log('📋 Current response buffer:', this.responseBuffer.length, 'records');
            
            // 清空响应缓存
            this.responseBuffer = [];
            
            // 发送简单的读取指令并持续监听
            console.log('Sending test command and listening for 5 seconds...');
            try {
                const command = '010300000001';
                const crc = this.calculateCRC16(command);
                await this.sendModbusCommand(command + crc);
                
                // 等待5秒并检查响应
                await new Promise(resolve => setTimeout(resolve, 5000));
                
                console.log('📊 Listening results:', {
                    ResponseCount: this.responseBuffer.length,
                    ResponseDetails: this.responseBuffer
                });
                
                if (this.responseBuffer.length === 0) {
                    console.warn('⚠️ No response received within 5 seconds. Possible reasons:');
                    console.warn('1. Incorrect device address');
                    console.warn('2. Device not connected or powered on');
                    console.warn('3. Bluetooth adapter configuration issue');
                    console.warn('4. Device baud rate mismatch');
                }
                
            } catch (error) {
                console.error('Continuous listening test failed:', error.message);
            }
            
            console.log('Continuous listening test completed');
        },
        
        // 切换UUID模式
        switchUuidMode() {
            if (this.isBluetoothConnected) {
                console.warn('⚠️ Please disconnect Bluetooth before switching UUID mode');
                return;
            }
            
            this.uuidMode = this.uuidMode === 'single' ? 'separate' : 'single';
            this.currentUuidMode = this.uuidMode === 'single' 
                ? 'Current UUID Mode: Single Mode (FFE1 Read/Write)' 
                : 'Current UUID Mode: Split Mode (FFE1 Read, FFE2 Write)';
            
            // 保存UUID模式
            try {
                uni.setStorageSync('uuidMode', this.uuidMode);
            } catch (e) {
                console.warn('Failed to save UUID mode:', e);
            }
            
            console.log('🔄 UUID mode switched to:', this.uuidMode === 'single' ? 'Single Mode' : 'Split Mode');
        },
        
        // UUID配置测试
        async testUuidConfiguration() {
            if (!this.isBluetoothConnected) {
                console.error('❌ Bluetooth not connected');
                return;
            }
            
            console.log('🧪 Starting UUID configuration test...');
            console.log('📋 Current configuration:', this.uuidMode === 'single' ? 'Single Mode' : 'Split Mode');
            console.log('📋 Read characteristic:', this.bluetoothCharacteristic?.uuid);
            console.log('📋 Write characteristic:', this.writeCharacteristic?.uuid);
            
            // 清空响应缓存
            this.responseBuffer = [];
            
            try {
                // 发送简单的Modbus指令测试通信
                const command = '010300000001';
                const crc = this.calculateCRC16(command);
                console.log('🔍 Sending test command:', command + crc);
                
                await this.sendModbusCommand(command + crc);
                
                // 等待响应
                await new Promise(resolve => setTimeout(resolve, 2000));
                
                if (this.responseBuffer.length > 0) {
                    console.log('✅ UUID configuration test successful!');
                    console.log('📊 Responses received:', this.responseBuffer.length, 'responses');
                    this.responseBuffer.forEach((resp, index) => {
                        console.log(`Response ${index + 1}:`, resp.hexString);
                    });
                } else {
                    console.log('❌ UUID configuration test failed, no response received');
                    console.log('💡 Suggestion: Try switching UUID mode and reconnecting');
                }
                
            } catch (error) {
                console.error('❌ UUID configuration test error:', error.message);
            }
        },
        
        // 连续监听测试（增强版）
        async testContinuousListening() {
            if (!this.isBluetoothConnected) {
                console.error('❌ Bluetooth not connected');
                return;
            }
            
            console.log('🔄 Starting continuous listening test...');
            console.log('📋 Current UUID mode:', this.uuidMode === 'single' ? 'Single Mode' : 'Split Mode');
            
            // 清空响应缓存
            this.responseBuffer = [];
            
            try {
                // 发送Modbus指令
                const command = '010300000001';
                const crc = this.calculateCRC16(command);
                console.log('📤 Sending command:', command + crc);
                
                await this.sendModbusCommand(command + crc);
                
                // 持续监听5秒
                console.log('👂 Starting 5-second listening...');
                await new Promise(resolve => setTimeout(resolve, 5000));
                
                console.log('📊 Listening results:');
                console.log('  Number of responses:', this.responseBuffer.length);
                
                if (this.responseBuffer.length > 0) {
                    this.responseBuffer.forEach((resp, index) => {
                        console.log(`  Response ${index + 1}:`, {
                            Time: new Date(resp.timestamp).toLocaleTimeString(),
                            Data: resp.hexString,
                            Length: resp.data.length
                        });
                    });
                } else {
                    console.warn('⚠️ No responses received. Possible reasons:');
                    console.warn('  1. Device address mismatch (currently using address 1)');
                    console.warn('  2. Incorrect UUID configuration');
                    console.warn('  3. Device not properly connected or configured');
                    console.warn('  4. Modbus parameter mismatch');
                }
                
            } catch (error) {
                console.error('❌ Continuous listening test failed:', error.message);
            }
            
            console.log('✅ Continuous listening test completed');
        },
        
        // 设备地址扫描
        async scanDeviceAddress() {
            if (!this.isBluetoothConnected) {
                console.error('❌ Bluetooth not connected');
                return;
            }
            
            console.log('🔍 Starting device address scan...');
            console.log('📋 Testing addresses 1-10, waiting 2 seconds for response each');
            
            // 清空响应缓存
            this.responseBuffer = [];
            
            for (let addr = 1; addr <= 10; addr++) {
                console.log(`\n🎯 Testing device address: ${addr}`);
                
                try {
                    // 构建读取指令：地址 + 功能码03 + 寄存器地址0000 + 数量0001
                    const addrHex = addr.toString(16).padStart(2, '0').toUpperCase();
                    const command = addrHex + '0300000001';
                    const crc = this.calculateCRC16(command);
                    const fullCommand = command + crc;
                    
                    console.log(`📤 Sending command: ${fullCommand}`);
                    
                    // 记录发送前的响应数量
                    const beforeCount = this.responseBuffer.length;
                    
                    // 发送指令
                    await this.sendModbusCommand(fullCommand);
                    
                    // 等待2秒
                    await new Promise(resolve => setTimeout(resolve, 2000));
                    
                    // 检查是否有新响应
                    const afterCount = this.responseBuffer.length;
                    if (afterCount > beforeCount) {
                        console.log(`✅ Address ${addr} has response!`);
                        const newResponses = this.responseBuffer.slice(beforeCount);
                        newResponses.forEach((resp, index) => {
                            console.log(`  Response ${index + 1}: ${resp.hexString}`);
                        });
                    } else {
                        console.log(`❌ Address ${addr} has no response`);
                    }
                    
                } catch (error) {
                    console.error(`❌ Error testing address ${addr}:`, error.message);
                }
            }
            
            console.log('\n📊 Address scan completed');
            console.log(`Total responses received: ${this.responseBuffer.length}`);
            
            if (this.responseBuffer.length === 0) {
                console.warn('⚠️ No responses from any address. Possible issues:');
                console.warn('  1. Device not properly configured for Modbus RTU mode');
                console.warn('  2. Baud rate mismatch (common: 9600, 19200, 38400, 115200)');
                console.warn('  3. Incorrect data bits, stop bits, or parity settings');
                console.warn('  4. Device in other communication protocol mode');
                console.warn('  5. Bluetooth module configuration issue');
            }
         },
         
         // 原始数据测试
         async testRawData() {
             if (!this.isBluetoothConnected) {
                 console.error('❌ Bluetooth not connected');
                 return;
             }
             
             console.log('🧪 Starting raw data test...');
             
             // 清空响应缓存
             this.responseBuffer = [];
             
             const testData = [
                 { name: 'Simple string', data: 'Hello' },
                 { name: 'AT command', data: 'AT\r\n' },
                 { name: 'Hex data', data: '01020304' },
                 { name: 'Single byte', data: 'A' },
                 { name: 'Carriage return', data: '\r\n' },
                 { name: 'Question mark', data: '?' }
             ];
             
             for (let i = 0; i < testData.length; i++) {
                 const test = testData[i];
                 console.log(`\n🎯 Test ${i + 1}: ${test.name}`);
                 
                 try {
                     // 记录发送前的响应数量
                     const beforeCount = this.responseBuffer.length;
                     
                     // 发送数据
                     let dataToSend;
                     if (test.name === 'Hex data') {
                         // 十六进制数据需要转换
                         dataToSend = this.hexStringToUint8Array(test.data);
                     } else {
                         // 字符串数据转换为字节数组
                         dataToSend = new TextEncoder().encode(test.data);
                     }
                     
                     console.log('📤 Sending data:', {
                         Raw: test.data,
                         ByteArray: Array.from(dataToSend),
                         Hex: Array.from(dataToSend).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase()
                     });
                     
                     await this.writeCharacteristic.writeValue(dataToSend);
                     console.log('✅ Data sent successfully');
                     
                     // 等待2秒
                     await new Promise(resolve => setTimeout(resolve, 2000));
                     
                     // 检查响应
                     const afterCount = this.responseBuffer.length;
                     if (afterCount > beforeCount) {
                         console.log(`✅ Response received!`);
                         const newResponses = this.responseBuffer.slice(beforeCount);
                         newResponses.forEach((resp, index) => {
                             console.log(`  Response ${index + 1}: ${resp.hexString}`);
                             // 尝试解析为文本
                             try {
                                 const text = new TextDecoder().decode(resp.data);
                                 console.log(`  Text parse: "${text}"`);
                             } catch (e) {
                                 console.log('  Cannot parse as text');
                             }
                         });
                     } else {
                         console.log(`❌ No response`);
                     }
                     
                 } catch (error) {
                     console.error(`❌ Test failed:`, error.message);
                 }
             }
             
             console.log('\n📊 Raw data test completed');
             console.log(`Total responses received: ${this.responseBuffer.length}`);
         },
         
         // 数据回环测试
         async testDataLoopback() {
             if (!this.isBluetoothConnected) {
                 console.error('❌ Bluetooth not connected');
                 return;
             }
             
             console.log('🔄 Starting data loopback test...');
             console.log('📋 Testing if device echoes sent data');
             
             // 清空响应缓存
             this.responseBuffer = [];
             
             const testMessages = ['TEST', '123', 'ABC', 'Hello World'];
             
             for (let i = 0; i < testMessages.length; i++) {
                 const message = testMessages[i];
                 console.log(`\n🎯 Test message ${i + 1}: "${message}"`);
                 
                 try {
                     // 记录发送前的响应数量
                     const beforeCount = this.responseBuffer.length;
                     
                     // 发送消息
                     const dataToSend = new TextEncoder().encode(message);
                     console.log('📤 Sending:', Array.from(dataToSend).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase());
                     
                     await this.writeCharacteristic.writeValue(dataToSend);
                     
                     // 等待1秒
                     await new Promise(resolve => setTimeout(resolve, 1000));
                     
                     // 检查响应
                     const afterCount = this.responseBuffer.length;
                     if (afterCount > beforeCount) {
                         console.log(`✅ Loopback response received!`);
                         const newResponses = this.responseBuffer.slice(beforeCount);
                         newResponses.forEach((resp, index) => {
                             const receivedText = new TextDecoder().decode(resp.data);
                             console.log(`  Response ${index + 1}: "${receivedText}" (${resp.hexString})`);
                             
                             if (receivedText === message) {
                                 console.log('  ✅ Exact match!');
                             } else if (receivedText.includes(message)) {
                                 console.log('  ⚠️ Partial match');
                             } else {
                                 console.log('  ❌ No match');
                             }
                         });
                     } else {
                         console.log(`❌ No loopback response`);
                     }
                     
                 } catch (error) {
                     console.error(`❌ Loopback test failed:`, error.message);
                 }
             }
             
             console.log('\n📊 Data loopback test completed');
         },
         
         // 设备信息检测
         async detectDeviceInfo() {
             if (!this.isBluetoothConnected) {
                 console.error('❌ Bluetooth not connected');
                 return;
             }
             
             console.log('🔍 Starting device info detection...');
             
             try {
                 // 获取设备基本信息
                 console.log('\n📱 Device basic info:');
                 console.log('  Device name:', this.bluetoothDevice.name || 'Unknown');
                 console.log('  Device ID:', this.bluetoothDevice.id);
                 console.log('  GATT connection status:', this.bluetoothDevice.gatt.connected);
                 
                 // 获取所有服务
                 console.log('\n🔧 Getting all services...');
                 const services = await this.bluetoothDevice.gatt.getPrimaryServices();
                 console.log(`  Found ${services.length} services:`);
                 
                 for (let i = 0; i < services.length; i++) {
                     const service = services[i];
                     console.log(`\n  Service ${i + 1}:`);
                     console.log(`    UUID: ${service.uuid}`);
                     console.log(`    Is primary: ${service.isPrimary}`);
                     
                     try {
                         // 获取服务的所有特征值
                         const characteristics = await service.getCharacteristics();
                         console.log(`    Number of characteristics: ${characteristics.length}`);
                         
                         for (let j = 0; j < characteristics.length; j++) {
                             const char = characteristics[j];
                             console.log(`\n    Characteristic ${j + 1}:`);
                             console.log(`      UUID: ${char.uuid}`);
                             console.log(`      Properties: {`);
                             console.log(`        Read: ${char.properties.read}`);
                             console.log(`        Write: ${char.properties.write}`);
                             console.log(`        Write without response: ${char.properties.writeWithoutResponse}`);
                             console.log(`        Notify: ${char.properties.notify}`);
                             console.log(`        Indicate: ${char.properties.indicate}`);
                             console.log(`        Authenticated signed writes: ${char.properties.authenticatedSignedWrites}`);
                             console.log(`        Reliable write: ${char.properties.reliableWrite}`);
                             console.log(`        Writable auxiliaries: ${char.properties.writableAuxiliaries}`);
                             console.log(`      }`);
                             
                             // 尝试读取特征值（如果支持读取）
                             if (char.properties.read) {
                                 try {
                                     const value = await char.readValue();
                                     const bytes = new Uint8Array(value.buffer);
                                     const hexString = Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase();
                                     console.log(`      Current value: ${hexString}`);
                                     
                                     // 尝试解析为文本
                                     try {
                                         const text = new TextDecoder().decode(bytes);
                                         if (text.match(/^[\x20-\x7E]*$/)) { // 可打印ASCII字符
                                             console.log(`      Text value: "${text}"`);
                                         }
                                     } catch (e) {
                                         // 忽略文本解析错误
                                     }
                                 } catch (readError) {
                                     console.log(`      Read failed: ${readError.message}`);
                                 }
                             }
                         }
                     } catch (charError) {
                         console.log(`    Failed to get characteristics: ${charError.message}`);
                     }
                 }
                 
                 // 检测设备类型
                 console.log('\n🎯 Device type analysis:');
                 const deviceName = (this.bluetoothDevice.name || '').toLowerCase();
                 const serviceUuids = services.map(s => s.uuid.toLowerCase());
                 
                 if (deviceName.includes('rs232') || deviceName.includes('rs485')) {
                     console.log('  Possible device type: RS232/RS485 serial to Bluetooth module');
                 }
                 
                 if (serviceUuids.includes('0000ffe0-0000-1000-8000-00805f9b34fb')) {
                     console.log('  Detected: Standard serial service (FFE0)');
                 }
                 
                 if (serviceUuids.some(uuid => uuid.startsWith('0000180'))) {
                     console.log('  Detected: Standard BLE service');
                 }
                 
                 // 推荐的通信方式
                 console.log('\n💡 Recommended communication method:');
                 if (this.readCharacteristic && this.writeCharacteristic) {
                     if (this.readCharacteristic.uuid === this.writeCharacteristic.uuid) {
                         console.log('  Recommended: Single characteristic mode (read/write same characteristic)');
                     } else {
                         console.log('  Recommended: Split characteristic mode (read/write different characteristics)');
                     }
                 }
                 
                 console.log('  Data format suggestions:');
                 console.log('    1. Try plain text commands (e.g., AT commands)');
                 console.log('    2. Try hexadecimal data');
                 console.log('    3. Check if specific end characters are required (\r\n)');
                 console.log('    4. Consider that the device may need an initialization sequence');
                 
             } catch (error) {
                 console.error('❌ Device info detection failed:', error.message);
             }
             
             console.log('\n📊 Device info detection completed');
         },
         
         // 基于读取的Modbus通信测试
         async testReadBasedModbus() {
             if (!this.isBluetoothConnected) {
                 console.error('❌ Bluetooth not connected');
                 return;
             }
             
             console.log('📖 Starting read-based Modbus communication test...');
             console.log('💡 Discovery: Device responds only when reading FFE1 characteristic, not when writing');
             
             // 清空响应缓存
             this.responseBuffer = [];
             
             try {
                 // 测试1：直接读取FFE1特征值
                 console.log('\n🎯 Test 1: Directly read FFE1 characteristic');
                 const beforeCount1 = this.responseBuffer.length;
                 
                 const value1 = await this.readCharacteristic.readValue();
                 const bytes1 = new Uint8Array(value1.buffer);
                 const hexString1 = Array.from(bytes1).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase();
                 
                 console.log('📥 Data read:', hexString1);
                 console.log('📊 Data analysis:', {
                     ByteArray: Array.from(bytes1),
                     DataLength: bytes1.length,
                     PossibleSlaveAddress: bytes1[0],
                     PossibleFunctionCode: '0x' + bytes1[1]?.toString(16)
                 });
                 
                 // 等待1秒检查是否有通知响应
                 await new Promise(resolve => setTimeout(resolve, 1000));
                 const afterCount1 = this.responseBuffer.length;
                 if (afterCount1 > beforeCount1) {
                     console.log('✅ Notification response received simultaneously');
                     const newResponses = this.responseBuffer.slice(beforeCount1);
                     newResponses.forEach((resp, index) => {
                         console.log(`  Notification ${index + 1}: ${resp.hexString}`);
                     });
                 }
                 
                 // 测试2：连续读取多次
                 console.log('\n🎯 Test 2: Read 5 times continuously, observe data changes');
                 for (let i = 1; i <= 5; i++) {
                     console.log(`\n  Reading ${i}/5:`);
                     const beforeCount = this.responseBuffer.length;
                     
                     const value = await this.readCharacteristic.readValue();
                     const bytes = new Uint8Array(value.buffer);
                     const hexString = Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase();
                     
                     console.log(`    Read result: ${hexString}`);
                     
                     // 检查数据是否变化
                     if (i > 1 && hexString === hexString1) {
                         console.log('    📊 Data unchanged (possibly static data)');
                     } else if (i > 1) {
                         console.log('    📊 Data changed (possibly dynamic data)');
                     }
                     
                     // 等待500ms
                     await new Promise(resolve => setTimeout(resolve, 500));
                     
                     // 检查通知
                     const afterCount = this.responseBuffer.length;
                     if (afterCount > beforeCount) {
                         console.log('    ✅ Notification response received');
                     }
                 }
                 
                 // 测试3：尝试写入后立即读取
                 console.log('\n🎯 Test 3: Write Modbus command and read immediately');
                 const modbusCommands = [
                     { name: 'Read holding register (address 10)', data: '0A 03 00 00 00 01 85 71' },
                     { name: 'Read input register (address 10)', data: '0A 04 00 00 00 01 C5 71' },
                     { name: 'Read coil status (address 10)', data: '0A 01 00 00 00 01 BC 71' }
                 ];
                 
                 for (let i = 0; i < modbusCommands.length; i++) {
                     const cmd = modbusCommands[i];
                     console.log(`\n  Test ${i + 1}: ${cmd.name}`);
                     
                     try {
                         // 发送Modbus指令
                         const cmdBytes = this.hexStringToUint8Array(cmd.data);
                         console.log(`    📤 Sending: ${cmd.data}`);
                         await this.writeCharacteristic.writeValue(cmdBytes);
                         
                         // 等待100ms让设备处理
                         await new Promise(resolve => setTimeout(resolve, 100));
                         
                         // 立即读取响应
                         const beforeCount = this.responseBuffer.length;
                         const value = await this.readCharacteristic.readValue();
                         const bytes = new Uint8Array(value.buffer);
                         const hexString = Array.from(bytes).map(b => b.toString(16).padStart(2, '0')).join(' ').toUpperCase();
                         
                         console.log(`    📥 Read response: ${hexString}`);
                         
                         // 分析响应
                         if (bytes.length >= 3 && bytes[0] === 0x0A) {
                             console.log('    ✅ Valid Modbus response from address 10 received');
                             console.log(`    📊 Function code: 0x${bytes[1].toString(16).toUpperCase()}`);
                             if (bytes[1] === 0x03 || bytes[1] === 0x04) {
                                 console.log(`    📊 Data bytes: ${bytes[2]}`);
                             }
                         } else {
                             console.log('    ⚠️ Response format not as expected');
                         }
                         
                         // 检查通知
                         await new Promise(resolve => setTimeout(resolve, 500));
                         const afterCount = this.responseBuffer.length;
                         if (afterCount > beforeCount) {
                             console.log('    ✅ Notification response received simultaneously');
                         }
                         
                     } catch (error) {
                         console.error(`    ❌ Test failed: ${error.message}`);
                     }
                 }
                 
             } catch (error) {
                 console.error('❌ Read test failed:', error.message);
             }
             
             console.log('\n📊 Read-based Modbus communication test completed');
             console.log('💡 Suggestion: If read operations can get responses, the device uses "request-response" mode');
             console.log('💡 You may need to write commands first, then read responses immediately instead of waiting for notifications');
         },

        // 验证特征值配置
        verifyCharacteristicConfig() {
            console.log('\n🔍 Verify characteristic configuration:');
            console.log('UUID mode:', this.uuidMode === 'single' ? 'Single Mode' : 'Split Mode');
            console.log('Bluetooth connection status:', this.isBluetoothConnected ? 'Connected' : 'Not connected');
            console.log('Write characteristic:', this.writeCharacteristic?.uuid || 'None');
            console.log('Read characteristic:', this.readCharacteristic?.uuid || 'None');
            
            if (!this.readCharacteristic) {
                console.error('❌ Critical issue: Read characteristic not configured!');
                return false;
            }
            
            if (!this.writeCharacteristic) {
                console.error('❌ Critical issue: Write characteristic not configured!');
                return false;
            }
            
            console.log('✅ Characteristic configuration normal');
            return true;
        },

        // 改进的Modbus通信测试（使用写入后读取模式）
        async testImprovedModbus() {
            if (!this.isBluetoothConnected) {
                this.errorMessage = 'Please connect Bluetooth device first';
                return;
            }

            console.log('=== Starting improved Modbus communication test ===');
            console.log('💡 Testing using write-then-read immediately mode');
            
            // 首先验证特征值配置
            if (!this.verifyCharacteristicConfig()) {
                this.errorMessage = 'Characteristic configuration error, cannot test';
                return;
            }
            
            try {
                // 测试1：验证设备地址10的通信
                console.log('\n🎯 Test 1: Verify Modbus communication with device address 10');
                const testCommands = [
                    { desc: 'Read holding register', cmd: '0A 03 00 00 00 01 85 71' },
                    { desc: 'Read input register', cmd: '0A 04 00 00 00 01 C5 71' },
                    { desc: 'Read coil status', cmd: '0A 01 00 00 00 01 BC 71' },
                    { desc: 'Read discrete input', cmd: '0A 02 00 00 00 01 F9 71' }
                ];

                for (const test of testCommands) {
                    console.log(`\n🔄 ${test.desc}`);
                    try {
                        const result = await this.sendModbusCommandWithRead(test.cmd, {
                            waitTime: 150,
                            useReadAfterWrite: true,
                            expectResponse: false
                        });
                        
                        if (result.response) {
                            console.log('✅ Response obtained successfully:', result.response);
                            
                            // 解析响应
                            const bytes = result.responseBytes;
                            if (bytes && bytes.length >= 3) {
                                console.log('📊 Response analysis:', {
                                    SlaveAddress: bytes[0],
                                    FunctionCode: '0x' + bytes[1].toString(16).toUpperCase(),
                                    DataBytes: bytes[2],
                                    CompleteData: bytes.slice(3, 3 + bytes[2])
                                });
                            }
                        } else {
                            console.log('⚠️ No direct response obtained');
                        }
                    } catch (error) {
                        console.log('❌ Test failed:', error.message);
                    }
                    
                    await new Promise(resolve => setTimeout(resolve, 300));
                }

                // 测试2：不同等待时间的优化
                console.log('\n🎯 Test 2: Optimize wait time (device address 10)');
                const waitTimes = [50, 100, 200, 300, 500];
                
                for (const waitTime of waitTimes) {
                    console.log(`\n⏱️ Wait time: ${waitTime}ms`);
                    try {
                        const result = await this.sendModbusCommandWithRead('0A 03 00 00 00 01 85 71', {
                            waitTime: waitTime,
                            useReadAfterWrite: true,
                            expectResponse: false
                        });
                        
                        if (result.response) {
                            console.log(`✅ Wait ${waitTime}ms successfully obtained response:`, result.response);
                        } else {
                            console.log(`⚠️ Wait ${waitTime}ms no response obtained`);
                        }
                    } catch (error) {
                        console.log(`❌ Wait ${waitTime}ms test failed:`, error.message);
                    }
                    
                    await new Promise(resolve => setTimeout(resolve, 200));
                }

                // 测试3：扫描其他可能的设备地址
                console.log('\n🎯 Test 3: Scan other device addresses');
                const addresses = [1, 2, 3, 5, 8, 15, 20, 247];
                
                for (const addr of addresses) {
                    const addrHex = addr.toString(16).padStart(2, '0').toUpperCase();
                    // 计算CRC（简化版，实际应该用完整的CRC计算）
                    const cmd = `${addrHex} 03 00 00 00 01`;
                    
                    console.log(`\n📡 Testing device address ${addr} (0x${addrHex})`);
                    try {
                        const result = await this.sendModbusCommandWithRead(cmd, {
                            waitTime: 150,
                            useReadAfterWrite: true,
                            expectResponse: false
                        });
                        
                        if (result.response) {
                            console.log(`✅ Address ${addr} has response:`, result.response);
                        } else {
                            console.log(`⚠️ Address ${addr} no response`);
                        }
                    } catch (error) {
                        console.log(`❌ Address ${addr} test failed:`, error.message);
                    }
                    
                    await new Promise(resolve => setTimeout(resolve, 200));
                }

                // 测试4：连续通信测试
                console.log('\n🎯 Test 4: Continuous communication stability test');
                let successCount = 0;
                const totalTests = 10;
                
                for (let i = 1; i <= totalTests; i++) {
                    console.log(`\n🔄 Continuous test ${i}/${totalTests}`);
                    try {
                        const result = await this.sendModbusCommandWithRead('0A 03 00 00 00 01 85 71', {
                            waitTime: 150,
                            useReadAfterWrite: true,
                            expectResponse: false
                        });
                        
                        if (result.response) {
                            successCount++;
                            console.log(`✅ ${i}th success:`, result.response);
                        } else {
                            console.log(`⚠️ ${i}th no response`);
                        }
                    } catch (error) {
                        console.log(`❌ ${i}th failed:`, error.message);
                    }
                    
                    await new Promise(resolve => setTimeout(resolve, 100));
                }
                
                console.log(`\n📊 Continuous communication statistics: ${successCount}/${totalTests} Success rate: ${(successCount/totalTests*100).toFixed(1)}%`);

                console.log('\n=== Improved Modbus communication test completed ===');
                
            } catch (error) {
                console.error('❌ Test process error:', error);
                this.errorMessage = 'Test failed: ' + error.message;
            }
        },

        // 发送测试指令（示例：读一个状态寄存器，可按说明书调整）
        async sendTestInstruction() {
            // 先确保H3A05=1
            await this.setH3A05To1();
            // 读取伺服电机转速寄存器：386H（0x0386），读取1个寄存器
            const frame = this.buildReadHoldingRegisters('0386', 1);
            await this.sendModbusCommand(frame);
        },
        
        // 开始运行电机
        async startRunning() {
            if (this.isRunning) return;
            if (!this.isBluetoothConnected) return;
            this.errorMessage = '';
            try {
                // 1. 启动伺服 (H03.11 = 1)
                const startServo = this.buildWriteSingleRegister('030B', '0001');
                await this.sendModbusCommand(startServo);
                this.isServoEnabled = true;
                
                // 2. 开始运行
                this.isRunning = true;
                this.elapsedTime = 0;
                
                // 启动运行时间计时器
                const runTimer = setInterval(() => {
                    this.elapsedTime++;
                }, 1000);
                
                // 计算总循环次数（loopCount为0时执行1次，为1时执行2次，以此类推）
                const totalLoops = Math.max(1, Number(this.loopCount) || 1);
                this.addConsoleLog('System', `Total loops: ${totalLoops}`);
                
                // 循环执行转动计划
                for (let loop = 0; loop < totalLoops; loop++) {
                    this.addConsoleLog('System', `Starting loop ${loop + 1}`);
                    
                    for (let i = 0; i < this.segments.length; i++) {
                        const seg = this.segments[i];
                        
                        // 更新当前段信息
                        this.currentSegment = i + 1;
                        this.totalSegments = this.segments.length;
                        this.currentSpeed = seg.speed;
                        this.currentDirection = seg.direction === 'cw' ? 'Clockwise' : 'Counterclockwise';
                        
                        // 启动电机前先停止电机
                        const stopF = this.buildWriteSingleRegister('030D', '0000');
                        const stopR = this.buildWriteSingleRegister('030F', '0000');
                        console.log('Stop motor, commands:', stopF, stopR);
                        await this.sendModbusCommand(stopF);
                        await this.sendModbusCommand(stopR);
                        await new Promise(r => setTimeout(r, 200)); // 等待电机停止
                        
                        // 设置当前段的速度 (H06.04)
                        console.log(`Current segment speed value: ${seg.speed}`);
                        const speedValue = Math.max(0, Math.floor(seg.speed));
                        console.log(`Converted speed value: ${speedValue}`);
                        const speedHex = speedValue.toString(16).padStart(4, '0');
                        console.log(`Speed hexadecimal: ${speedHex}`);
                        const setSpeed = this.buildWriteSingleRegister('0604', speedHex);
                        console.log(`Set speed command: ${setSpeed}`);
                        await this.sendModbusCommand(setSpeed);
                        
                        // 等待速度设置生效
                        await new Promise(r => setTimeout(r, 500)); // 增加等待时间，确保速度设置完全生效
                        
                        // 如果不是最后一段，设置到下一段的加减速时间
                        if (i < this.segments.length - 1) {
                            const nextSeg = this.segments[i + 1];
                            const accelerationTime = seg.accelerationTime || 1000;
                            const decelerationTime = seg.decelerationTime || 1000;
                            
                            // 设置加速时间 (H12.03)
                            const accelerationHex = Math.max(0, Math.floor(accelerationTime / 10)).toString(16).padStart(4, '0');
                            const setAcceleration = this.buildWriteSingleRegister('1203', accelerationHex);
                            await this.sendModbusCommand(setAcceleration);
                            
                            // 设置减速时间 (H12.04)
                            const decelerationHex = Math.max(0, Math.floor(decelerationTime / 10)).toString(16).padStart(4, '0');
                            const setDeceleration = this.buildWriteSingleRegister('1204', decelerationHex);
                            await this.sendModbusCommand(setDeceleration);
                            
                            // 等待加减速设置生效
                            await new Promise(r => setTimeout(r, 200));
                        }
                        
                        // 启动电机
                        if (seg.direction === 'cw') {
                            // 点动正转启动 (H03.13 = 1)
                            const startF = this.buildWriteSingleRegister('030D', '0001');
                            console.log('Start clockwise, command:', startF);
                            await this.sendModbusCommand(startF);
                            
                            // 倒计时并更新剩余时间
                            let remaining = Math.max(0, Math.floor(seg.time));
                            const countdownTimer = setInterval(() => {
                                this.remainingTime = remaining;
                                remaining--;
                                if (remaining < 0) {
                                    clearInterval(countdownTimer);
                                }
                            }, 1000);
                            
                            await new Promise(r => setTimeout(r, Math.max(0, Math.floor(seg.time)) * 1000));
                            
                            // 点动正转停止 (H03.13 = 0)
                            const stopF = this.buildWriteSingleRegister('030D', '0000');
                            console.log('Stop clockwise, command:', stopF);
                            await this.sendModbusCommand(stopF);
                        } else {
                            // 点动反转启动 (H03.15 = 1)
                            const startR = this.buildWriteSingleRegister('030F', '0001');
                            console.log('Start counterclockwise, command:', startR);
                            await this.sendModbusCommand(startR);
                            
                            // 倒计时并更新剩余时间
                            let remaining = Math.max(0, Math.floor(seg.time));
                            const countdownTimer = setInterval(() => {
                                this.remainingTime = remaining;
                                remaining--;
                                if (remaining < 0) {
                                    clearInterval(countdownTimer);
                                }
                            }, 1000);
                            
                            await new Promise(r => setTimeout(r, Math.max(0, Math.floor(seg.time)) * 1000));
                            
                            // 点动反转停止 (H03.15 = 0)
                            const stopR = this.buildWriteSingleRegister('030F', '0000');
                            console.log('Stop counterclockwise, command:', stopR);
                            await this.sendModbusCommand(stopR);
                        }
                        
                        // 等待电机完全停止
                        await new Promise(r => setTimeout(r, 300));
                    }
                    
                    // 循环之间添加短暂延迟
                    if (loop < totalLoops - 1) {
                        this.addConsoleLog('System', `Loop ${loop + 1} completed, preparing for next loop`);
                        await new Promise(r => setTimeout(r, 500)); // 循环间隔
                    }
                }
                
                // 清除计时器
                clearInterval(runTimer);
                
                // 3. 运行完成后停止伺服
                const stopServo = this.buildWriteSingleRegister('030B', '0000');
                await this.sendModbusCommand(stopServo);
                this.isServoEnabled = false;
                this.isRunning = false;
                
                // 重置状态
                this.currentSegment = 1;
                this.totalSegments = this.segments.length;
                this.currentSpeed = 0;
                this.currentDirection = 'Stopped';
                this.remainingTime = 0;
                
                this.addConsoleLog('System', 'Motor operation completed');
            } catch (error) {
                this.errorMessage = 'Start failed: ' + (error.message || error);
                this.addConsoleLog('Error', 'Start failed: ' + (error.message || error));
                // 出错时也要停止伺服
                try {
                    const stopServo = this.buildWriteSingleRegister('030B', '0000');
                    await this.sendModbusCommand(stopServo);
                    this.isServoEnabled = false;
                } catch (e) {}
                this.isRunning = false;
                
                // 重置状态
                this.currentSegment = 1;
                this.totalSegments = this.segments.length;
                this.currentSpeed = 0;
                this.currentDirection = '停止';
                this.elapsedTime = 0;
                this.remainingTime = 0;
            }
        },
        
        // 停止电机
        async stopRunning() {
            this.errorMessage = '';
            try {
                const stopF = this.buildWriteSingleRegister('030D', '0000');
                const stopR = this.buildWriteSingleRegister('030F', '0000');
                await this.sendModbusCommand(stopF);
                await this.sendModbusCommand(stopR);
                this.isRunning = false;
            } catch (error) {
                this.errorMessage = '停止失败: ' + (error.message || error);
            }
        },
        
        // 其他原有方法保持不变
        toggleRunModeOptions() {
            this.showRunModeOptions = !this.showRunModeOptions;
            this.showEndpointOptions = false;
            this.showCycleOptions = false;
        },
        toggleEndpointOptions() {
            if (this.isCycleDisabled) return;
            this.showEndpointOptions = !this.showEndpointOptions;
            this.showRunModeOptions = false;
            this.showCycleOptions = false;
        },
        toggleCycleOptions() {
            if (this.isCycleDisabled) return;
            this.showCycleOptions = !this.showCycleOptions;
            this.showRunModeOptions = false;
            this.showEndpointOptions = false;
        },
        selectEndpoint(num) {
            this.selectedEndpoint = num;
            this.showEndpointOptions = false;
            this.currentEndpoint = `当前终点段数：${num}`;
            uni.setStorageSync('selectedEndpoint', num);
        },
        selectCycle(num) {
            this.selectedCycle = num;
            this.showCycleOptions = false;
            this.currentCycle = `当前循环次数：${num}`;
        },
        selectRunMode(mode) {
            this.currentRunMode = `当前运行方式：${mode}`;
            this.showRunModeOptions = false;
            
            if (mode === '单次运行后停机') {
                this.isCycleDisabled = true;
                this.selectedCycle = 0;
                this.currentCycle = '当前循环次数：1';
                this.showCycleOptions = false;
            } else if (mode === '循环N次') {
                this.isCycleDisabled = false;
                this.showCycleOptions = true;
                this.showEndpointOptions = false;
            } else {
                this.isCycleDisabled = false;
            }
        },

        // 分析Modbus响应
        analyzeModbusResponse(response) {
            if (!response || response.length < 4) {
                console.log('响应数据不足，无法分析');
                return { valid: false, error: '响应数据不足' };
            }

            const deviceAddress = response[0];
            const functionCode = response[1];
            
            console.log(`设备地址: ${deviceAddress.toString(16).padStart(2, '0').toUpperCase()}`);
            console.log(`功能码: ${functionCode.toString(16).padStart(2, '0').toUpperCase()}`);

            // 检查是否为错误响应
            if (functionCode >= 0x80) {
                const errorCode = response[2];
                const errorMessage = this.getModbusErrorMessage(errorCode);
                console.log(`Modbus错误 - 错误码: ${errorCode.toString(16).padStart(2, '0').toUpperCase()}, 错误信息: ${errorMessage}`);
                return { valid: false, error: errorMessage, errorCode };
            }

            // 分析正常响应
            switch (functionCode) {
                case 0x03: // 读保持寄存器
                case 0x04: // 读输入寄存器
                    if (response.length >= 3) {
                        const byteCount = response[2];
                        const dataBytes = response.slice(3, 3 + byteCount);
                        console.log(`数据字节数: ${byteCount}`);
                        console.log(`数据内容: ${Array.from(dataBytes).map(b => b.toString(16).padStart(2, '0').toUpperCase()).join(' ')}`);
                        
                        // 解析为16位寄存器值
                        const registers = [];
                        for (let i = 0; i < dataBytes.length; i += 2) {
                            if (i + 1 < dataBytes.length) {
                                const value = (dataBytes[i] << 8) | dataBytes[i + 1];
                                registers.push(value);
                            }
                        }
                        console.log(`寄存器值: ${registers.map(r => r.toString()).join(', ')}`);
                        return { valid: true, functionCode, registers, rawData: dataBytes };
                    }
                    break;

                case 0x06: // 写单个寄存器
                    if (response.length >= 6) {
                        const registerAddress = (response[2] << 8) | response[3];
                        const registerValue = (response[4] << 8) | response[5];
                        console.log(`写入寄存器地址: ${registerAddress.toString(16).padStart(4, '0').toUpperCase()}`);
                        console.log(`写入值: ${registerValue}`);
                        return { valid: true, functionCode, registerAddress, registerValue };
                    }
                    break;

                case 0x10: // 写多个寄存器
                    if (response.length >= 6) {
                        const startAddress = (response[2] << 8) | response[3];
                        const registerCount = (response[4] << 8) | response[5];
                        console.log(`写入起始地址: ${startAddress.toString(16).padStart(4, '0').toUpperCase()}`);
                        console.log(`写入寄存器数量: ${registerCount}`);
                        return { valid: true, functionCode, startAddress, registerCount };
                    }
                    break;
            }

            return { valid: true, functionCode, rawResponse: response };
        },

        // 获取Modbus错误信息
        getModbusErrorMessage(errorCode) {
            const errorMessages = {
                0x01: '非法功能码',
                0x02: '非法数据地址',
                0x03: '非法数据值',
                0x04: '从站设备故障',
                0x05: '确认',
                0x06: '从站设备忙',
                0x08: '存储奇偶性差错',
                0x0A: '不可用网关路径',
                0x0B: '网关目标设备未能响应'
            };
            return errorMessages[errorCode] || `未知错误码: ${errorCode.toString(16).padStart(2, '0').toUpperCase()}`;
        },

        // 验证CRC校验
        verifyCRC(data) {
            if (data.length < 2) return false;
            
            const receivedCRC = (data[data.length - 1] << 8) | data[data.length - 2];
            const calculatedCRC = this.calculateCRC16(data.slice(0, -2));
            
            const isValid = receivedCRC === calculatedCRC;
            console.log(`CRC校验: ${isValid ? '通过' : '失败'}`);
            console.log(`接收到的CRC: ${receivedCRC.toString(16).padStart(4, '0').toUpperCase()}`);
            console.log(`计算的CRC: ${calculatedCRC.toString(16).padStart(4, '0').toUpperCase()}`);
            
            return isValid;
        },

        // 增强的Modbus指令发送（带响应分析）
        async sendModbusCommandWithAnalysis(frame, description = '') {
            if (!this.writeCharacteristic) {
                console.log('写特征值未初始化');
                return null;
            }

            try {
                console.log(`\n=== 发送Modbus指令${description ? ': ' + description : ''} ===`);
                console.log(`发送数据: ${Array.from(frame).map(b => b.toString(16).padStart(2, '0').toUpperCase()).join(' ')}`);
                
                // 清空响应缓存
                this.receivedData = [];
                
                // 发送指令
                await this.writeCharacteristic.writeValue(frame);
                
                // 等待响应
                await new Promise(resolve => setTimeout(resolve, 200));
                
                if (this.receivedData.length > 0) {
                    console.log(`接收数据: ${Array.from(this.receivedData).map(b => b.toString(16).padStart(2, '0').toUpperCase()).join(' ')}`);
                    
                    // 验证CRC
                    const crcValid = this.verifyCRC(this.receivedData);
                    
                    // 分析响应
                    const analysis = this.analyzeModbusResponse(this.receivedData);
                    
                    return {
                        success: true,
                        data: this.receivedData,
                        crcValid,
                        analysis
                    };
                } else {
                    console.log('未收到响应数据');
                    return { success: false, error: '无响应' };
                }
            } catch (error) {
                console.error('发送Modbus指令失败:', error);
                return { success: false, error: error.message };
            }
        },

        // 10秒电机旋转测试
        async testMotorRotation() {
            if (this.isMotorTesting) return;
            
            this.isMotorTesting = true;
            this.errorMessage = '';
            console.log('🔄 开始10秒电机旋转测试');
            
            try {
                // 1. 伺服使能 (地址4写1)
                console.log('🔧 执行伺服使能...');
                const enableCommand = this.servoAddress.toString(16).padStart(2, '0') + '0600040001';
                const enableCRC = this.calculateCRC16(enableCommand);
                await this.sendModbusCommand(enableCommand + enableCRC);
                await new Promise(resolve => setTimeout(resolve, 100));
                
                // 2. 设置速度为500rpm (较慢的测试速度)
                console.log('⚙️ 设置测试速度500rpm...');
                const testSpeed = 500;
                const speedHex = testSpeed.toString(16).padStart(4, '0');
                const speedCommand = this.servoAddress.toString(16).padStart(2, '0') + '06014A' + speedHex;
                const speedCRC = this.calculateCRC16(speedCommand);
                await this.sendModbusCommand(speedCommand + speedCRC);
                await new Promise(resolve => setTimeout(resolve, 100));
                
                // 3. 触发内部位置模式开始旋转
                console.log('🚀 开始旋转...');
                const triggerCommand = this.servoAddress.toString(16).padStart(2, '0') + '0601490001';
                const triggerCRC = this.calculateCRC16(triggerCommand);
                await this.sendModbusCommand(triggerCommand + triggerCRC);
                
                // 4. 等待10秒
                console.log('⏱️ 旋转10秒...');
                await new Promise(resolve => setTimeout(resolve, 10000));
                
                // 5. 停止电机 (伺服失能)
                console.log('🛑 停止电机...');
                const disableCommand = this.servoAddress.toString(16).padStart(2, '0') + '0600040000';
                const disableCRC = this.calculateCRC16(disableCommand);
                await this.sendModbusCommand(disableCommand + disableCRC);
                
                console.log('✅ 10秒旋转测试完成');
                
            } catch (error) {
                console.error('❌ 旋转测试失败:', error);
                this.errorMessage = '旋转测试失败: ' + (error.message || error);
                
                // 确保电机停止
                try {
                    const disableCommand = this.servoAddress.toString(16).padStart(2, '0') + '0600040000';
                    const disableCRC = this.calculateCRC16(disableCommand);
                    await this.sendModbusCommand(disableCommand + disableCRC);
                } catch (stopError) {
                    console.error('停止电机失败:', stopError);
                }
            } finally {
                this.isMotorTesting = false;
            }
        },
        
        // 状态监控模拟
        startStatusSimulation() {
            // 模拟状态更新
            setInterval(() => {
                if (this.isRunning) {
                    // 模拟电机运行状态
                    this.currentSpeed = Math.floor(Math.random() * 200) + 800; // 800-1000 r/min
                    this.currentDirection = Math.random() > 0.5 ? '正转' : '反转';
                    this.elapsedTime += 1;
                    this.remainingTime = Math.max(0, this.remainingTime - 1);
                    
                    // 模拟段数切换
                    if (this.elapsedTime % 10 === 0 && this.currentSegment < this.totalSegments) {
                        this.currentSegment++;
                        this.remainingTime = Math.floor(Math.random() * 30) + 20; // 20-50秒
                    }
                } else {
                    this.currentSpeed = 0;
                    this.currentDirection = '停止';
                    if (this.elapsedTime > 0) {
                        this.elapsedTime = 0;
                        this.currentSegment = 1;
                        this.remainingTime = 0;
                    }
                }
            }, 1000);
        },
        
        // 控制台相关方法
        toggleConsole() {
            this.isConsoleExpanded = !this.isConsoleExpanded;
            if (this.isConsoleExpanded && this.consoleLogs.length === 0) {
                // 添加一些初始日志
                this.addConsoleLog('系统', '控制台已启动');
                this.addConsoleLog('状态', '状态监控已激活');
            }
        },
        // 切换参数面板展开状态
        toggleParamPanel() {
            this.isParamPanelExpanded = !this.isParamPanelExpanded;
        },
        
        addConsoleLog(type, message) {
            const now = new Date();
            const timeStr = now.toLocaleTimeString();
            this.consoleLogs.unshift({
                time: timeStr,
                type: type,
                message: message
            });
            
            // 限制日志数量
            if (this.consoleLogs.length > 50) {
                this.consoleLogs = this.consoleLogs.slice(0, 50);
            }
        }
    }
};
</script>
<style>
page {
    width: 100%;
    height: 100%;
    background: #eef2f7;
    overflow: hidden;
}

button {
    margin: 0;
    padding: 0;
    line-height: 1.2;
    border-radius: 0;
    background: transparent;
}

button::after {
    border: none;
}

.page-wrapper {
    box-sizing: border-box;
    width: 100%;
    height: 100vh;
    background: #eef2f7;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
}

.motor-page {
    position: relative;
    box-sizing: border-box;
    width: 390px;
    height: 844px;
    max-width: 100vw;
    max-height: 100vh;
    padding: 16px 14px 18px;
    padding-top: calc(16px + env(safe-area-inset-top));
    padding-bottom: calc(18px + env(safe-area-inset-bottom));
    background: linear-gradient(135deg, #d0e3ff, #f6fbff);
    color: #333333;
    overflow: hidden;
    box-shadow: 0 0 24px rgba(15, 23, 42, 0.12);
}

.title-bar {
    box-sizing: border-box;
    width: 100%;
    height: 34px;
    margin-bottom: 6px;
    display: grid;
    grid-template-columns: 34px minmax(0, 1fr) 34px;
    align-items: center;
}

.back-btn {
    box-sizing: border-box;
    width: 30px;
    height: 30px;
    border-radius: 9px;
    background: rgba(255, 255, 255, 0.72);
    border: 1px solid rgba(208, 227, 255, 0.95);
    color: #0066cc;
    font-size: 28px;
    line-height: 26px;
    font-weight: 400;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 7px rgba(0, 100, 200, 0.12);
}

.back-btn:active {
    transform: scale(0.96);
}

.title {
    display: block;
    text-align: center;
    font-size: 18px;
    line-height: 34px;
    font-weight: 700;
    color: #2f3a4a;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.title-placeholder {
    width: 34px;
    height: 34px;
}

.page-scroll {
    box-sizing: border-box;
    width: 100%;
    height: calc(100% - 40px);
    overflow: hidden;
}

.main-panel {
    box-sizing: border-box;
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.param-panel,
.status-panel,
.console-panel {
    box-sizing: border-box;
    width: 100%;
    border: 1.5px solid #ffcc80;
    border-radius: 14px;
    background: linear-gradient(135deg, #ffffff, #f3ecff);
    box-shadow: 0 4px 14px rgba(0, 100, 200, 0.13);
    overflow: hidden;
}

.param-header,
.status-header,
.console-header,
.params-header {
    box-sizing: border-box;
    width: 100%;
    min-height: 42px;
    padding: 10px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
}

.panel-title,
.status-title,
.console-title,
.params-title {
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

.toggle-btn {
    width: 34px;
    height: 30px;
    border-radius: 8px;
    background: #e8f4ff;
    border: 1px solid #d0e3ff;
    color: #0066cc;
    font-size: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
}

.param-body {
    box-sizing: border-box;
    width: 100%;
    padding: 0 10px 10px;
}

.segment-toolbar {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 4px;
    margin-bottom: 8px;
}

.segment-count {
    grid-column: 1 / -1;
    display: block;
    text-align: right;
    font-size: 12px;
    line-height: 1.4;
    color: #667085;
}

.action-buttons {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 4px;
}

.action-button,
.modal-button,
.load-button,
.delete-button {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    height: 38px;
    padding: 0 8px;
    border-radius: 10px;
    background: #0066cc;
    color: #ffffff;
    font-size: 13px;
    font-weight: 500;
    line-height: 1.2;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    white-space: normal;
    word-break: break-word;
    box-shadow: 0 2px 7px rgba(0, 100, 200, 0.18);
}

.action-button:active,
.modal-button:active,
.load-button:active,
.delete-button:active,
.plan-btn:active {
    transform: scale(0.98);
}

.action-button[disabled],
.modal-button[disabled] {
    background: #b9c6d4;
    color: #ffffff;
    box-shadow: none;
}

.error-message {
    box-sizing: border-box;
    width: 100%;
    padding: 8px 10px;
    border-radius: 10px;
    background: rgba(255, 77, 79, 0.12);
    color: #d92d20;
    font-size: 12px;
    line-height: 1.45;
}

/* 分段配置 */
.segment-scroll {
    width: 100%;
    height: 250px;
}

.segment-list {
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.segment-item {
    box-sizing: border-box;
    width: 100%;
    padding: 8px;
    border-radius: 11px;
    background: rgba(255, 255, 255, 0.86);
    border: 1px solid rgba(208, 227, 255, 0.95);
    box-shadow: 0 1px 4px rgba(0, 100, 200, 0.08);
}

.segment-title {
    display: block;
    font-size: 13px;
    line-height: 1.25;
    font-weight: 700;
    color: #2f3a4a;
    margin-bottom: 5px;
}
/* 分段配置卡片 */
.segment-scroll {
    width: 100%;
    height: 210px;
}
.segment-field {
    box-sizing: border-box;
    width: 100%;
    margin-bottom: 6px;
}
.segment-list {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.segment-item {
    box-sizing: border-box;
    width: 100%;
    padding: 9px;
    border-radius: 11px;
    background: rgba(255, 255, 255, 0.86);
    border: 1px solid rgba(208, 227, 255, 0.95);
    box-shadow: 0 1px 4px rgba(0, 100, 200, 0.08);
}

.segment-title {
    display: block;
    font-size: 13px;
    line-height: 1.3;
    font-weight: 700;
    color: #2f3a4a;
    margin-bottom: 7px;
}

.segment-field {
    box-sizing: border-box;
    width: 100%;
    margin-bottom: 8px;
}

.segment-field:last-child {
    margin-bottom: 0;
}

.field-label {
    display: block;
    font-size: 12px;
    line-height: 1.35;
    color: #667085;
    margin-bottom: 5px;
}

/* 自定义转动方向选择器 */
.direction-options {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 4px;
}

.direction-option {
    box-sizing: border-box;
    height: 32px;
    padding: 0 8px;
    border-radius: 9px;
    background: #ffffff;
    border: 1px solid #d0e3ff;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    color: #475467;
    transition: transform 0.15s ease, border-color 0.15s ease, background 0.15s ease;
}

.direction-option.active {
    background: #e8f4ff;
    border-color: #0066cc;
    color: #0066cc;
}

.direction-option:active {
    transform: scale(0.98);
}

.direction-dot {
    box-sizing: border-box;
    width: 11px;
    height: 11px;
    border-radius: 50%;
    border: 2px solid #b8d1ff;
    background: #ffffff;
    flex-shrink: 0;
}

.direction-option.active .direction-dot {
    border-color: #0066cc;
    background: #0066cc;
    box-shadow: inset 0 0 0 2px #ffffff;
}

.direction-text {
    font-size: 12px;
    line-height: 1.2;
    font-weight: 600;
    white-space: nowrap;
}

/* 输入框 */
.input,
.modal-input,
.picker {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    height: 32px;
    padding: 0 9px;
    border-radius: 9px;
    border: 1px solid #d0e3ff;
    background: #ffffff;
    color: #2f3a4a;
    font-size: 13px;
}

.input,
.modal-input,
.picker {
    box-sizing: border-box;
    width: 100%;
    min-width: 0;
    height: 34px;
    padding: 0 9px;
    border-radius: 8px;
    border: 1px solid #d0e3ff;
    background: #ffffff;
    color: #2f3a4a;
    font-size: 13px;
}

/* 状态监控 */
.status-panel {
    margin-top: 0;
}

.status-header {
    padding-bottom: 6px;
}

.status-indicator {
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex-shrink: 0;
}

.status-indicator.online {
    background: #12b76a;
    box-shadow: 0 0 6px rgba(18, 183, 106, 0.55);
}

.status-indicator.offline {
    background: #f04438;
    box-shadow: 0 0 6px rgba(240, 68, 56, 0.5);
}

.status-content {
    box-sizing: border-box;
    width: 100%;
    padding: 0 10px 10px;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 4px;
}

.status-item {
    box-sizing: border-box;
    min-height: 52px;
    padding: 8px 10px;
    border-radius: 10px;
    background: rgba(255, 255, 255, 0.78);
    border: 1px solid rgba(208, 227, 255, 0.9);
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.status-item-full {
    grid-column: 1 / -1;
}

.status-label {
    font-size: 12px;
    line-height: 1.35;
    color: #667085;
    margin-bottom: 3px;
}

.status-value {
    font-size: 14px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

/* 控制台 */
.console-panel {
    margin-top: 10px;
}

.console-header {
    min-height: 40px;
}

.console-toggle {
    font-size: 14px;
    color: #0066cc;
}

.console-panel.expanded {
    height: 180px;
}

.console-content {
    box-sizing: border-box;
    height: 138px;
    padding: 8px 10px 10px;
    background: rgba(20, 28, 40, 0.95);
}

.console-item {
    display: grid;
    grid-template-columns: 58px 52px minmax(0, 1fr);
    gap: 5px;
    align-items: start;
    margin-bottom: 5px;
    font-size: 10px;
    line-height: 1.35;
}

.console-time {
    color: #98a2b3;
}

.console-type {
    color: #fdb022;
}

.console-message {
    color: #ffffff;
    word-break: break-word;
}

/* 弹窗 */
.modal-overlay,
.preview-overlay {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    z-index: 99;
    box-sizing: border-box;
    padding: 16px;
    background: rgba(15, 23, 42, 0.45);
    display: flex;
    align-items: center;
    justify-content: center;
}

.preview-overlay {
    z-index: 120;
}

.modal-content,
.preview-content {
    box-sizing: border-box;
    width: 100%;
    max-width: 360px;
    max-height: 760px;
    padding: 14px;
    border-radius: 14px;
    background: #ffffff;
    box-shadow: 0 16px 40px rgba(15, 23, 42, 0.28);
    overflow-y: auto;
}

.compact-modal {
    max-height: 430px;
}

.modal-title {
    display: block;
    text-align: center;
    font-size: 17px;
    line-height: 1.35;
    font-weight: 700;
    color: #2f3a4a;
    margin-bottom: 12px;
}

.modal-body {
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.modal-label {
    font-size: 13px;
    line-height: 1;
    color: #475467;
}

.modal-actions {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2px;
    margin-top: 12px;
}

.single-action {
    grid-template-columns: 1fr;
}

.modal-button {
    background: #e8f4ff;
    color: #0066cc;
    border: 1px solid #d0e3ff;
    box-shadow: none;
}

.modal-button.primary {
    background: #0066cc;
    color: #ffffff;
    border: 1px solid #0066cc;
}

/* 计划管理 */
.plan-actions {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2px;
    margin-bottom: 10px;
}

.plan-btn {
    box-sizing: border-box;
    width: 100%;
    min-height: 60px;
    padding: 10px 2px;
    border-radius: 12px;
    background: #e8f4ff;
    border: 1px solid #d0e3ff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 2px;
}

.btn-icon {
    font-size: 22px;
    line-height: 1;
}

.btn-text {
    font-size: 12px;
    line-height: 1.3;
    color: #0066cc;
    text-align: center;
}

.current-params {
    box-sizing: border-box;
    width: 100%;
    border-radius: 12px;
    background: #f8fbff;
    border: 1px solid #d0e3ff;
    overflow: hidden;
}

.params-header {
    min-height: 40px;
    padding: 10px;
}

.refresh-btn {
    width: 32px;
    height: 22px;
    border-radius: 8px;
    background: #ffffff;
    border: 1px solid #d0e3ff;
    display: flex;
    align-items: center;
    justify-content: center;
}

.refresh-icon {
    font-size: 16px;
}

.params-content {
    box-sizing: border-box;
    width: 100%;
    padding: 0 10px 10px;
    display: grid;
    grid-template-columns: 1fr;
    gap: 4px;
}

.param-item {
    box-sizing: border-box;
    min-height: 48px;
    padding: 8px 10px;
    border-radius: 9px;
    background: #ffffff;
    border: 1px solid rgba(208, 227, 255, 0.9);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4px;
}

.param-label,
.param-value {
    font-size: 12px;
    line-height: 1.35;
}

.param-label {
    color: #667085;
}

.param-value {
    color: #2f3a4a;
    font-weight: 600;
    text-align: right;
}

.segments-detail {
    box-sizing: border-box;
    width: 100%;
    padding: 0 10px 10px;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.segments-title {
    display: block;
    font-size: 13px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

/* 计划选择 */
.saved-plans-selector {
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.saved-plan-select-item {
    box-sizing: border-box;
    width: 100%;
    padding: 10px;
    border-radius: 12px;
    background: #f8fbff;
    border: 1px solid #d0e3ff;
    display: flex;
    flex-direction: column;
    gap: 4px;
}

.saved-plan-select-item.selected {
    border-color: #0066cc;
    box-shadow: 0 0 0 2px rgba(0, 102, 204, 0.12);
}

.saved-plan-info {
    display: flex;
    flex-direction: column;
    gap: 2px;
}

.saved-plan-name {
    font-size: 14px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

.saved-plan-detail {
    font-size: 11px;
    line-height: 1.35;
    color: #667085;
}

.saved-plan-actions {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 2px;
}

.load-button {
    height: 34px;
    background: #0066cc;
    color: #ffffff;
}

.delete-button {
    height: 34px;
    background: #fff1f0;
    color: #d92d20;
    border: 1px solid #ffccc7;
    box-shadow: none;
}

.empty-text {
    display: block;
    text-align: center;
    color: #667085;
    font-size: 13px;
    line-height: 1.5;
    padding: 16px 0;
}

.preview-content {
    max-height: 620px;
}

.preview-panel {
    box-sizing: border-box;
    width: 100%;
    max-height: 460px;
    padding: 10px;
    border-radius: 12px;
    background: #f8fbff;
    overflow-y: auto;
}

/* 小屏适配 */
@media screen and (max-width: 430px) {
    .page-wrapper {
        align-items: stretch;
        justify-content: stretch;
    }

    .motor-page {
        width: 100vw;
        height: 100vh;
        max-width: none;
        max-height: none;
        box-shadow: none;
    }

    .modal-content,
    .preview-content {
        max-width: calc(100vw - 32px);
    }
}

@media screen and (max-width: 360px) {
    .motor-page {
        padding-left: 12px;
        padding-right: 12px;
    }

    .title {
        font-size: 18px;
    }

    .segment-row {
        grid-template-columns: 78px minmax(0, 1fr);
    }

    .direction-row {
        grid-template-columns: 78px minmax(0, 1fr) minmax(0, 1fr);
    }

    .action-button,
    .modal-button {
        font-size: 12px;
        height: 36px;
    }

    .status-content {
        grid-template-columns: 1fr;
    }

    .status-item-full {
        grid-column: auto;
    }

    .console-item {
        grid-template-columns: 52px 48px minmax(0, 1fr);
    }
}
</style>