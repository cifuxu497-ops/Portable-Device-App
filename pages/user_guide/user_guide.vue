<template>
    <view class="page-wrapper">
        <view class="guide-page">
            <!-- 标题栏 -->
            <view class="title-bar">
                <button class="back-btn" @tap="goBack">‹</button>
                <text class="title">用户说明</text>
                <view class="title-placeholder"></view>
            </view>

            <scroll-view class="content" scroll-y="true">
                <view class="section">
                    <text class="section-title">软件简介</text>
                    <text class="section-text">
                        本软件用于电机控制、试纸条图像分析、批量分析和语言设置。用户可根据实际需求选择对应功能模块。
                    </text>
                </view>

                <view class="section">
                    <text class="section-title">电机控制</text>

                    <view class="guide-item">
                        <text class="guide-index">1</text>
                        <text class="guide-text">进入电机控制页面后，先连接蓝牙设备。</text>
                    </view>

                    <view class="guide-item">
                        <text class="guide-index">2</text>
                        <text class="guide-text">设置转动方向、速度、时间和循环次数。</text>
                    </view>

                    <view class="guide-item">
                        <text class="guide-index">3</text>
                        <text class="guide-text">确认参数后启动伺服，再开始运行。</text>
                    </view>
                </view>

                <view class="section">
                    <text class="section-title">试纸条分析</text>

                    <view class="guide-item">
                        <text class="guide-index">1</text>
                        <text class="guide-text">点击选择图片，从相册中选择单张试纸条图片。</text>
                    </view>

                    <view class="guide-item">
                        <text class="guide-index">2</text>
                        <text class="guide-text">点击开始处理，系统会上传图片到后端程序进行分析。</text>
                    </view>

                    <view class="guide-item">
                        <text class="guide-index">3</text>
                        <text class="guide-text">分析完成后页面会显示 Band_T、Band_C、T/C 和处理结果图。</text>
                    </view>
                </view>

                <view class="section">
                    <text class="section-title">批量分析</text>

                    <view class="guide-item">
                        <text class="guide-index">1</text>
                        <text class="guide-text">点击上传多张图片，可一次选择多张试纸条图片。</text>
                    </view>

                    <view class="guide-item">
                        <text class="guide-index">2</text>
                        <text class="guide-text">点击开始批量分析，系统会逐张上传并计算 T/C。</text>
                    </view>

                    <view class="guide-item">
                        <text class="guide-index">3</text>
                        <text class="guide-text">结果列表中只显示每张图片对应的 T/C 值。</text>
                    </view>
                </view>

                <view class="section warning-section">
                    <text class="section-title">注意事项</text>

                    <view class="notice-item">
                        <text class="notice-dot">•</text>
                        <text class="notice-text">进行试纸条分析前，请先启动后端程序 app.py。</text>
                    </view>

                    <view class="notice-item">
                        <text class="notice-dot">•</text>
                        <text class="notice-text">浏览器本机测试可以使用 127.0.0.1:5000。</text>
                    </view>

                    <view class="notice-item">
                        <text class="notice-dot">•</text>
                        <text class="notice-text">真机测试时，需要把接口地址改为电脑的局域网 IP。</text>
                    </view>

                    <view class="notice-item">
                        <text class="notice-dot">•</text>
                        <text class="notice-text">蓝牙、电机控制等功能通常需要在 App 或真机环境下测试。</text>
                    </view>
                </view>
            </scroll-view>
        </view>
    </view>
</template>

<script>
export default {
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

.guide-page {
    position: relative;
    box-sizing: border-box;
    width: 390px;
    height: 844px;
    max-width: 100vw;
    max-height: 100vh;
    padding: 12px 12px 14px;
    padding-top: calc(12px + env(safe-area-inset-top));
    padding-bottom: calc(14px + env(safe-area-inset-bottom));
    background: linear-gradient(135deg, #d0e3ff, #f6fbff);
    color: #333333;
    overflow: hidden;
    box-shadow: 0 0 24px rgba(15, 23, 42, 0.12);
}

/* 标题栏 */
.title-bar {
    box-sizing: border-box;
    width: 100%;
    height: 34px;
    margin-bottom: 10px;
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
    font-size: 20px;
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

/* 内容 */
.content {
    box-sizing: border-box;
    width: 100%;
    height: calc(100% - 44px);
    overflow: hidden;
}

.section {
    box-sizing: border-box;
    width: 100%;
    padding: 13px;
    margin-bottom: 10px;
    border: 1.5px solid #ffcc80;
    border-radius: 14px;
    background: linear-gradient(135deg, #ffffff, #f3ecff);
    box-shadow: 0 4px 14px rgba(0, 100, 200, 0.13);
}

.section-title {
    display: block;
    font-size: 15px;
    line-height: 1.35;
    font-weight: 700;
    color: #2f3a4a;
    margin-bottom: 9px;
}

.section-text {
    display: block;
    font-size: 13px;
    line-height: 1.6;
    color: #667085;
}

.guide-item {
    box-sizing: border-box;
    width: 100%;
    min-height: 38px;
    display: grid;
    grid-template-columns: 24px minmax(0, 1fr);
    column-gap: 8px;
    align-items: start;
    margin-bottom: 8px;
}

.guide-item:last-child {
    margin-bottom: 0;
}

.guide-index {
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: #e8f4ff;
    color: #0066cc;
    font-size: 12px;
    line-height: 22px;
    font-weight: 700;
    text-align: center;
}

.guide-text {
    display: block;
    font-size: 13px;
    line-height: 1.55;
    color: #475467;
}

.warning-section {
    background: linear-gradient(135deg, #ffffff, #fff8e6);
}

.notice-item {
    box-sizing: border-box;
    width: 100%;
    display: grid;
    grid-template-columns: 16px minmax(0, 1fr);
    column-gap: 4px;
    align-items: start;
    margin-bottom: 7px;
}

.notice-item:last-child {
    margin-bottom: 0;
}

.notice-dot {
    font-size: 16px;
    line-height: 1.4;
    color: #f79009;
    text-align: center;
}

.notice-text {
    display: block;
    font-size: 12px;
    line-height: 1.55;
    color: #667085;
}

/* 手机端真实尺寸 */
@media screen and (max-width: 430px) {
    .page-wrapper {
        align-items: stretch;
        justify-content: stretch;
    }

    .guide-page {
        width: 100vw;
        height: 100vh;
        max-width: none;
        max-height: none;
        box-shadow: none;
    }
}

/* 小屏进一步压缩 */
@media screen and (max-width: 360px) {
    .guide-page {
        padding-left: 10px;
        padding-right: 10px;
    }

    .title {
        font-size: 18px;
    }

    .section {
        padding: 11px;
    }

    .section-title {
        font-size: 14px;
    }

    .section-text,
    .guide-text {
        font-size: 12px;
    }
}
</style>