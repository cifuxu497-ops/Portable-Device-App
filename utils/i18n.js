// i18n国际化管理

// 语言包
const messages = {
    'zh-CN': {
        // 首页

        welcome: '欢迎使用电机控制系统 🎉',
        motorControl: '电机控制',
        motorControlDesc: '控制电机运行参数和状态',
        testAnalysis: '试纸条图像分析',
        testAnalysisDesc: '分析单张试纸条数据和结果',
        languageSetting: '语言设置',
        languageSettingDesc: '切换系统语言',
        
        // 语言设置页面
        selectLanguage: '选择语言',
        languageDescription: '语言说明',
        languageDescriptionText: '选择您偏好的语言，系统将在所有页面使用该语言显示内容。',
        languageChanged: '语言已切换',
        confirm: '确认',
        
        // 电机设置页面
        motorSettings: '电机设置',
        connectBluetooth: '连接蓝牙',
        disconnectBluetooth: '断开蓝牙',
        startServo: '启动伺服',
        stopServo: '关闭伺服',
        startRunning: '开始运行',
        stopRunning: '结束运行',
        planSettings: '计划设置',
        parameterSettings: '参数设置',
        statusMonitoring: '状态监控',
        console: '控制台',
        addSegment: '添加段',
        deleteSegment: '删除段',
        removeLatestSegment: '删除最新段',
        selectSegmentToDelete: '选择要删除的段',
        removeSelectedSegment: '删除所选段',
        loopCount: '循环次数：',
        loopCountDialog: '循环次数',
        enterLoopCount: '请输入循环次数（默认0次）：',
        confirmSettings: '确认设置',
        segment: '段',
        segmentNumber: '第 {index} 段',
        rotationDirection: '转动方向',
        clockwise: '正转',
        counterclockwise: '反转',
        speed: '速度 (r/min)',
        time: '时间 (秒)',
        motorStatusMonitoring: '电机状态监控',
        currentSegment: '当前段数：',
        currentSpeed: '当前转速：',
        direction: '转动方向：',
        elapsedTime: '已运行时间：',
        remainingTime: '剩余时间：',
        stopped: '停止',
        planManagement: '计划管理',
        saveCurrentPlan: '保存当前计划',
        loadPlan: '载入计划',
        currentParams: '当前参数',
        totalSegments: '总段数：',
        servoAddress: '伺服地址：',
        segmentDetails: '分段详情：',
        directionLabel: '方向：',
        speedLabel: '速度：',
        timeLabel: '时间：',
        seconds: '秒',
        close: '关闭',
        selectPlan: '选择计划',
        preview: '预览',
        
        // 试纸分析页面
        testStripAnalysis: '试纸分析',
        selectImage: '选择图片',
        startProcessing: '开始处理',
        cancel: '取消',
        indicators: '指标',
        value: '数值',
        tcRatio: 'T/C 比值',
        concentration: '浓度 (ng/mL)',
        extractedReactionArea: '提取反应区',
        testStrip: '检测条带',
        processing: '处理中',
        pleaseSelectImage: '请先选择图片',
        uploadFailed: '上传失败',
        processingFailed: '处理失败',
        serverResponseError: '服务器响应格式错误',
        prompt: '提示',
        ok: '确定',
        
        // 计划管理
        noSavedPlans: '没有保存的计划',
        planPreview: '计划预览',
        closePreview: '关闭预览',
        loadSelectedPlan: '加载所选计划',
        
        // 其他页面
        speedSettings: '速度设置',
        rotationSpeedSettings: '转速设置',
        timeSettings: '时间设置',
        statusMonitoringPage: '状态监控',
        detailedSettings: '详细设置',
        parameterSettingsPage: '参数设置',
        planManagement: '计划管理',
        
        // 错误信息
        bluetoothNotConnected: '蓝牙未连接',
        commandSendFailed: '指令发送失败',
        bluetoothInitializationFailed: '蓝牙初始化失败',
        deviceConnectionFailed: '设备连接失败',
        serviceAcquisitionFailed: '获取服务失败',
        characteristicAcquisitionFailed: '获取特征失败',
        notificationActivationFailed: '启用特征值变化监听失败',
		batchAnalysis: '批量分析',
		batchAnalysisDesc: '一次上传多张试纸条图片并批量计算 T/C',
		
		userGuide: '用户说明',
		userGuideDesc: '查看软件功能、操作流程和注意事项',
		
		imageSelection: '图片选择',
		selectedCount: '张',
		uploadMultipleImages: '上传多张图片',
		clearSelection: '取消选择',
		batchPlaceholder: '请选择需要批量分析的试纸条图片',
		startBatchAnalysis: '开始批量分析',
		analysisResults: '分析结果',
		noResults: '暂无结果',
		batchResultDesc: '批量分析完成后将在这里显示 T/C 比值',
		tcRatioText: 'T/C 比值',
		
		softwareIntro: '软件简介',
		softwareIntroText: '本软件用于电机控制、试纸条图像分析、批量分析和语言设置。用户可根据实际需求选择对应功能模块。',
		motorControlGuide: '电机控制',
		stripAnalysisGuide: '试纸条分析',
		batchAnalysisGuide: '批量分析',
		notice: '注意事项',
		
		guideMotorStep1: '进入电机控制页面后，先连接蓝牙设备。',
		guideMotorStep2: '设置转动方向、速度、时间和循环次数。',
		guideMotorStep3: '确认参数后启动伺服，再开始运行。',
		
		guideStripStep1: '点击选择图片，从相册中选择单张试纸条图片。',
		guideStripStep2: '点击开始处理，系统会上传图片到后端程序进行分析。',
		guideStripStep3: '分析完成后页面会显示 Band_T、Band_C、T/C 和处理结果图。',
		
		guideBatchStep1: '点击上传多张图片，可一次选择多张试纸条图片。',
		guideBatchStep2: '点击开始批量分析，系统会逐张上传并计算 T/C。',
		guideBatchStep3: '结果列表中只显示每张图片对应的 T/C 值。',
		
		noticeBackend: '进行试纸条分析前，请先启动后端程序 app.py。',
		noticeLocalTest: '浏览器本机测试可以使用 127.0.0.1:5000。',
		noticeRealDevice: '真机测试时，需要把接口地址改为电脑的局域网 IP。',
		noticeBluetooth: '蓝牙、电机控制等功能通常需要在 App 或真机环境下测试。',
		
		stripImage: '试纸条图片',
		stripImageHint: '请选择图片或点击 Capture 进行相机捕获',
		capture: 'Capture',
		analysisIndicators: '分析指标',
		extractedReactionAreaText: '提取反应区',
		detectedStrip: '检测条带',
		resultPlaceholderText: '处理完成后将在此显示 Band_T、Band_C 和 T/C',
		stripImage: '试纸条图片',
		stripImageHint: '请选择图片或点击 Capture 进行相机捕获',
		capture: 'Capture',
		analysisIndicators: '分析指标',
		extractedReactionAreaText: '提取反应区',
		detectedStrip: '检测条带',
		resultPlaceholderText: '处理完成后将在此显示 Band_T、Band_C 和 T/C',
		extractedRegionT: 'T区提取图',
		extractedRegionC: 'C区提取图',
		
		batchAnalysis: '批量分析',
		imageSelection: '图片选择',
		selectedCount: '张',
		uploadMultipleImages: '上传多张图片',
		clearSelection: '取消选择',
		batchPlaceholder: '请选择需要批量分析的试纸条图片',
		selected: '已选择',
		startBatchAnalysis: '开始批量分析',
		analysisResults: '分析结果',
		resultCount: '条',
		noResults: '暂无结果',
		batchResultDesc: '批量分析完成后将在这里显示 T/C 比值',
		selectImageFailed: '选择图片失败',
		pleaseSelectImageFirst: '请先选择图片',
		batchProcessing: '批量处理中',
		batchSuccessPartial: '张分析成功',
		batchFailedPartial: '张处理失败',
		batchAllDone: '已全部分析完成',
		batchFailed: '批量分析失败',
		analysisFailed: '分析失败',
		responseParseFailed: '响应解析失败',
		uploadFailed: '上传失败'
    },
    'en-US': {
        // Home
        home: 'Home',
        welcome: 'Welcome to the Smartphone Application',
        motorControl: 'Motor Control',
        motorControlDesc: 'Control motor running parameters and status',
        testAnalysis: 'Test Strip Image Analysis',
        testAnalysisDesc: 'Analyze test strip data and results',
        batchAnalysis: 'Batch Test Strip Analysis',
        batchAnalysisDesc: 'Upload multiple strip images and calculate',
        userGuide: 'User Guide',
        userGuideDesc: 'View software functions, workflow, and notes',
        languageSetting: 'Language Settings',
        languageSettingDesc: 'Switch the system display language',
    
        // Language settings page
        selectLanguage: 'Select Language',
        languageDescription: 'Language Description',
        languageDescriptionText: 'Select your preferred language. The system will display all page content in the selected language.',
        languageChanged: 'Language changed',
        confirm: 'Confirm',
    
        // Motor settings page
        motorSettings: 'Motor Settings',
        connectBluetooth: 'Connect Bluetooth',
        disconnectBluetooth: 'Disconnect Bluetooth',
        startServo: 'Enable Servo',
        stopServo: 'Disable Servo',
        startRunning: 'Start Operation',
        stopRunning: 'Stop Operation',
        planSettings: 'Operation Plan Settings',
        parameterSettings: 'Parameter Settings',
        statusMonitoring: 'Status Monitoring',
        console: 'Operation Log',
        addSegment: 'Add Operation Stage',
        deleteSegment: 'Delete Operation Stage',
        removeLatestSegment: 'Delete Latest Operation Stage',
        selectSegmentToDelete: 'Select Operation Stage to Delete',
        removeSelectedSegment: 'Delete Selected Operation Stage',
        loopCount: 'Loop Count:',
        loopCountDialog: 'Loop Count',
        enterLoopCount: 'Please enter the loop count. Default value: 1.',
        confirmSettings: 'Confirm Settings',
        segment: 'Stage',
        segmentNumber: 'Stage {index}',
        rotationDirection: 'Rotation Direction',
        clockwise: 'Clockwise',
        counterclockwise: 'Counterclockwise',
        speed: 'Speed (r/min)',
        time: 'Time (s)',
        motorStatusMonitoring: 'Motor Status Monitoring',
        currentSegment: 'Current Stage:',
        currentSpeed: 'Current Speed:',
        direction: 'Direction:',
        elapsedTime: 'Elapsed Time:',
        remainingTime: 'Remaining Time:',
        stopped: 'Stopped',
        planManagement: 'Operation Plan Management',
        saveCurrentPlan: 'Save Current Plan',
        loadPlan: 'Load Plan',
        currentParams: 'Current Operating Parameters',
        totalSegments: 'Total Number of Stages:',
        servoAddress: 'Servo Driver Address:',
        segmentDetails: 'Operation Stage Details:',
        directionLabel: 'Direction:',
        speedLabel: 'Speed:',
        timeLabel: 'Time:',
        seconds: 's',
        close: 'Close',
        selectPlan: 'Select Plan',
        preview: 'Preview',
    
        // Test strip image analysis page
        testStripAnalysis: 'Test Strip Image Analysis',
        selectImage: 'Select Image',
        startProcessing: 'Start Analysis',
        cancel: 'Cancel',
        indicators: 'Indicators',
        analysisIndicators: 'Analysis Indicators',
        value: 'Value',
        tcRatio: 'T/C Ratio',
        tcRatioText: 'T/C Ratio',
        concentration: 'Concentration (ng/mL)',
        stripImage: 'Test Strip Image',
        stripImageHint: 'Select an image or tap Image Capture',
        capture: 'Image Capture',
        extractedReactionArea: 'Extracted Reaction Area',
        extractedReactionAreaText: 'Extracted Reaction Area',
        testStrip: 'Test Strip',
        detectedStrip: 'Extracted Band Area',
        extractedRegionT: 'Extracted Band_T',
        extractedRegionC: 'Extracted Band_C',
        resultPlaceholderText: 'Band_T, Band_C, and T/C ratio will be displayed after analysis',
        processing: 'Analyzing',
        pleaseSelectImage: 'Please select a test strip image first',
        uploadFailed: 'Image upload failed',
        processingFailed: 'Image analysis failed',
        serverResponseError: 'Invalid server response format',
        prompt: 'Prompt',
        ok: 'OK',
    
        // Batch analysis page
        imageSelection: 'Image Selection',
        selectedCount: 'images',
        uploadMultipleImages: 'Select Images',
        clearSelection: 'Clear Selection',
        batchPlaceholder: 'Please select test strip images for batch analysis',
        selected: 'Selected',
        startBatchAnalysis: 'Start Batch Analysis',
        analysisResults: 'Analysis Results',
        resultCount: 'items',
        noResults: 'No Analysis Results',
        batchResultDesc: 'T/C ratios for each image will be displayed after batch analysis',
        selectImageFailed: 'Image selection failed',
        pleaseSelectImageFirst: 'Please select test strip images first',
        batchProcessing: 'Batch Analyzing',
        batchSuccessPartial: 'images analyzed successfully',
        batchFailedPartial: 'images failed',
        batchAllDone: 'Batch analysis completed',
        batchFailed: 'Batch analysis failed',
        analysisFailed: 'Analysis failed',
        responseParseFailed: 'Response parsing failed',
    
        // User guide page
        softwareIntro: 'System Introduction',
        softwareIntroText: 'This system integrates motor control, test strip image analysis, batch analysis, and language switching. It can support test strip image acquisition, analysis result calculation, and auxiliary control of the experimental workflow.',
        motorControlGuide: 'Motor Control Module',
        stripAnalysisGuide: 'Test Strip Image Analysis Module',
        batchAnalysisGuide: 'Batch Analysis Module',
        notice: 'Precautions',
    
        guideMotorStep1: 'Enter the motor control page and connect the Bluetooth device first.',
        guideMotorStep2: 'Set the rotation direction, rotational speed, operation time, and loop count.',
        guideMotorStep3: 'Confirm the parameters, enable the servo, and start operation.',
    
        guideStripStep1: 'Tap Select Image and choose a single test strip image from the local album.',
        guideStripStep2: 'Tap Start Analysis. The system will upload the image to the backend service for processing.',
        guideStripStep3: 'After analysis, Band_T, Band_C, the T/C ratio, and image processing results will be displayed.',
    
        guideBatchStep1: 'Tap Select Images to select multiple test strip images at once.',
        guideBatchStep2: 'Tap Start Batch Analysis. The system will upload the images one by one and calculate the T/C ratio.',
        guideBatchStep3: 'The result list displays the T/C ratio corresponding to each image.',
    
        noticeBackend: 'Start the backend service app.py before performing test strip image analysis.',
        noticeLocalTest: 'For local browser testing, 127.0.0.1:5000 can be used as the backend API address.',
        noticeRealDevice: 'For real-device testing, change the API address to the LAN IP address of the computer running the backend service.',
        noticeBluetooth: 'Bluetooth connection and motor control functions should be tested in the real-device App environment.',
    
        // Plan management
        noSavedPlans: 'No Saved Plans',
        planPreview: 'Plan Preview',
        closePreview: 'Close Preview',
        loadSelectedPlan: 'Load Selected Plan',
    
        // Other pages
        speedSettings: 'Speed Settings',
        rotationSpeedSettings: 'Rotational Speed Settings',
        timeSettings: 'Time Settings',
        statusMonitoringPage: 'Status Monitoring',
        detailedSettings: 'Detailed Settings',
        parameterSettingsPage: 'Parameter Settings',
    
        // Error messages
        bluetoothNotConnected: 'Bluetooth is not connected',
        commandSendFailed: 'Failed to send command',
        bluetoothInitializationFailed: 'Bluetooth initialization failed',
        deviceConnectionFailed: 'Device connection failed',
        serviceAcquisitionFailed: 'Failed to acquire service',
        characteristicAcquisitionFailed: 'Failed to acquire characteristic',
        notificationActivationFailed: 'Failed to enable characteristic value change notification'
    }
};

// 当前语言
let currentLanguage = uni.getStorageSync('language') || 'zh-CN';

// 获取翻译
function t(key) {
    // 每次调用都从存储中获取最新的语言设置
    currentLanguage = uni.getStorageSync('language') || 'zh-CN';
    return messages[currentLanguage][key] || key;
}

// 切换语言
function setLanguage(lang) {
    currentLanguage = lang;
    uni.setStorageSync('language', lang);
    // 触发语言变更事件
    uni.$emit('languageChange', lang);
}

// 获取当前语言
function getLanguage() {
    return currentLanguage;
}

export default {
    t,
    setLanguage,
    getLanguage,
    messages
};