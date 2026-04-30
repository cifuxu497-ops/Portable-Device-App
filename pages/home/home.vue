<template>
    <view class="page-wrapper">
        <view class="home-page">
            <!-- 顶部标题 -->
            <view class="header">
                <view class="title-wrapper">
                    <image src="/static/logo.png" class="logo" mode="aspectFit" />
                    <text class="title">Portable Devce App</text>
                </view>
                <text class="bell">🔔</text>
            </view>

            <!-- 欢迎信息 -->
            <view class="welcome">
                <text class="welcome-text">{{ $t('welcome') }}</text>
            </view>

            <!-- 中间图标 -->
            <view class="icon-container">
                <view class="icon-wrapper">
                    <view class="icon-border">
                        <view class="icon-inner"></view>
                    </view>
                </view>
            </view>

            <!-- 功能列表 -->
            <view class="function-list">
                <!-- 电机控制 -->
                <view class="function-item" @click="navigateToMotorControl">
                    <view class="function-icon motor-icon">
                        <text class="icon-text">⚙️</text>
                    </view>

                    <view class="function-content">
                        <text class="function-title">{{ $t('motorControl') }}</text>
                        <text class="function-desc">{{ $t('motorControlDesc') }}</text>
                    </view>

                    <view class="function-arrow">→</view>
                </view>

                <!-- 试纸分析 -->
                <view class="function-item" @click="navigateToTestAnalysis">
                    <view class="function-icon test-icon">
                        <text class="icon-text">📊</text>
                    </view>

                    <view class="function-content">
                        <text class="function-title">{{ $t('testAnalysis') }}</text>
                        <text class="function-desc">{{ $t('testAnalysisDesc') }}</text>
                    </view>

                    <view class="function-arrow">→</view>
                </view>

                <!-- 批量分析 -->
                <view class="function-item" @click="navigateToBatchAnalysis">
                    <view class="function-icon batch-icon">
                        <text class="icon-text">📁</text>
                    </view>

                    <view class="function-content">
                        <text class="function-title">{{ $t('batchAnalysis') }}</text>
                        <text class="function-desc">{{ $t('batchAnalysisDesc') }}</text>
                    </view>

                    <view class="function-arrow">→</view>
                </view>

                <!-- 用户说明 -->
                <view class="function-item" @click="navigateToUserGuide">
                    <view class="function-icon guide-icon">
                        <text class="icon-text">📘</text>
                    </view>

                    <view class="function-content">
                        <text class="function-title">{{ $t('userGuide') }}</text>
                        <text class="function-desc">{{ $t('userGuideDesc') }}</text>
                    </view>

                    <view class="function-arrow">→</view>
                </view>

                <!-- 语言设置 -->
                <view class="function-item" @click="navigateToLanguageSetting">
                    <view class="function-icon lang-icon">
                        <text class="icon-text">🌐</text>
                    </view>

                    <view class="function-content">
                        <text class="function-title">{{ $t('languageSetting') }}</text>
                        <text class="function-desc">{{ $t('languageSettingDesc') }}</text>
                    </view>

                    <view class="function-arrow">→</view>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
export default {
    data() {
        return {
            currentLanguage: uni.getStorageSync('language') || 'zh-CN'
        };
    },

    mounted() {
        uni.$on('languageChange', this.handleLanguageChange);
    },

    beforeDestroy() {
        uni.$off('languageChange', this.handleLanguageChange);
    },

    methods: {
        handleLanguageChange() {
            this.currentLanguage = uni.getStorageSync('language') || 'zh-CN';
            this.$forceUpdate();
        },

        navigateToMotorControl() {
            uni.navigateTo({
                url: '/pages/index/index'
            });
        },

        navigateToTestAnalysis() {
            uni.navigateTo({
                url: '/pages/strip/strip'
            });
        },

        navigateToBatchAnalysis() {
            uni.navigateTo({
                url: '/pages/strip_batch/strip_batch'
            });
        },

        navigateToUserGuide() {
            uni.navigateTo({
                url: '/pages/user_guide/user_guide'
            });
        },

        navigateToLanguageSetting() {
            uni.navigateTo({
                url: '/pages/language/language'
            });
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

.home-page {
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

/* 顶部区域 */
.header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    width: 100%;
    height: 36px;
    margin-bottom: 14px;
}

.title-wrapper {
    display: flex;
    align-items: center;
    min-width: 0;
}

.logo {
    width: 32px;
    height: 32px;
    margin-right: 8px;
    flex-shrink: 0;
}

.title {
    font-size: 19px;
    line-height: 1.25;
    font-weight: 600;
    color: #2f3a4a;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.bell {
    flex-shrink: 0;
    font-size: 20px;
    line-height: 1;
    margin-left: 10px;
}

/* 欢迎文字 */
.welcome {
    width: 100%;
    height: 22px;
    margin-bottom: 16px;
}

.welcome-text {
    display: block;
    font-size: 13px;
    line-height: 22px;
    color: #667085;
}

/* 中间示意图 */
.icon-container {
    display: flex;
    justify-content: center;
    width: 100%;
    height: 50px;
    margin-bottom: 20px;
}

.icon-wrapper {
    width: 150px;
    height: 46px;
}

.icon-border {
    box-sizing: border-box;
    width: 100%;
    height: 100%;
    border: 2px solid #ffcc80;
    border-radius: 23px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #d0e3ff, #f0f8ff);
    box-shadow: 0 3px 10px rgba(0, 100, 200, 0.14);
}

.icon-inner {
    width: 66px;
    height: 24px;
    background-color: #0066cc;
    border-radius: 12px;
    position: relative;
}

.icon-inner::before,
.icon-inner::after {
    content: '';
    position: absolute;
    width: 8px;
    height: 8px;
    background-color: #ffffff;
    border-radius: 50%;
    top: 50%;
    transform: translateY(-50%);
}

.icon-inner::before {
    left: 17px;
}

.icon-inner::after {
    right: 17px;
}

/* 功能列表 */
.function-list {
    display: flex;
    flex-direction: column;
    width: 100%;
    gap: 15px;
}

.function-item {
    box-sizing: border-box;
    width: 100%;
    height: 80px;
    display: flex;
    align-items: center;
    padding: 9px 10px;
    border: 1.5px solid #ffcc80;
    border-radius: 13px;
    box-shadow: 0 4px 14px rgba(0, 100, 200, 0.13);
    transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.function-item:nth-child(1) {
    background: linear-gradient(135deg, #f3ecff, #ffffff);
}

.function-item:nth-child(2) {
    background: linear-gradient(135deg, #ffffff, #f3ecff);
}

.function-item:nth-child(3) {
    background: linear-gradient(315deg, #f3ecff, #ffffff);
}

.function-item:nth-child(4) {
    background: linear-gradient(135deg, #ffffff, #f3ecff);
}

.function-item:nth-child(5) {
    background: linear-gradient(315deg, #f3ecff, #ffffff);
}

.function-item:active {
    transform: scale(0.985);
    box-shadow: 0 2px 8px rgba(0, 100, 200, 0.1);
}

.function-icon {
    width: 38px;
    height: 38px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-right: 10px;
    flex-shrink: 0;
    background: #e8f4ff;
    border: 1px solid #d0e3ff;
    box-shadow: 0 2px 7px rgba(0, 100, 200, 0.12);
}

.motor-icon,
.test-icon,
.batch-icon,
.guide-icon,
.lang-icon {
    background: #e8f4ff;
    border: 1px solid #d0e3ff;
}

.icon-text {
    font-size: 20px;
    line-height: 1;
}

.function-content {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.function-title {
    display: block;
    font-size: 14px;
    line-height: 1.3;
    font-weight: 600;
    color: #2f3a4a;
    margin-bottom: 2px;
}

.function-desc {
    display: block;
    font-size: 11px;
    line-height: 1.35;
    color: #667085;
}

.function-arrow {
    width: 20px;
    flex-shrink: 0;
    margin-left: 6px;
    font-size: 17px;
    line-height: 1;
    color: #0066cc;
    text-align: right;
}

/* 手机端或窄屏设备使用真实设备尺寸 */
@media screen and (max-width: 430px) {
    .page-wrapper {
        align-items: stretch;
        justify-content: stretch;
    }

    .home-page {
        width: 100vw;
        height: 100vh;
        max-width: none;
        max-height: none;
        box-shadow: none;
    }
}

/* 小屏手机进一步压缩 */
@media screen and (max-width: 360px) {
    .home-page {
        padding-left: 12px;
        padding-right: 12px;
    }

    .title {
        font-size: 18px;
    }

    .logo {
        width: 30px;
        height: 30px;
    }

    .icon-container {
        height: 46px;
        margin-bottom: 16px;
    }

    .icon-wrapper {
        width: 140px;
        height: 42px;
    }

    .function-list {
        gap: 8px;
    }

    .function-item {
        height: 62px;
        padding: 8px 9px;
    }

    .function-icon {
        width: 36px;
        height: 36px;
        margin-right: 9px;
    }

    .icon-text {
        font-size: 18px;
    }

    .function-title {
        font-size: 13px;
    }

    .function-desc {
        font-size: 10.5px;
    }
}
</style>