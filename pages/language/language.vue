<template>
    <view class="page-wrapper">
        <view class="language-page">
            <!-- 标题栏 -->
            <view class="title-bar">
                <button class="back-btn" @tap="goBack">‹</button>
                <text class="title">{{ $t('languageSetting') }}</text>
                <view class="title-placeholder"></view>
            </view>

            <view class="content">
                <view class="section">
                    <text class="section-title">{{ $t('selectLanguage') }}</text>

                    <view class="language-list">
                        <view class="language-item" :class="{ active: currentLanguage === 'zh-CN' }" @click="selectLanguage('zh-CN')">
                            <view class="language-info">
                                <text class="language-name">中文</text>
                                <text class="language-code">简体中文</text>
                            </view>

                            <view class="radio" :class="{ checked: currentLanguage === 'zh-CN' }">
                                <view class="radio-inner" v-if="currentLanguage === 'zh-CN'"></view>
                            </view>
                        </view>

                        <view class="language-item" :class="{ active: currentLanguage === 'en-US' }" @click="selectLanguage('en-US')">
                            <view class="language-info">
                                <text class="language-name">English</text>
                                <text class="language-code">English (US)</text>
                            </view>

                            <view class="radio" :class="{ checked: currentLanguage === 'en-US' }">
                                <view class="radio-inner" v-if="currentLanguage === 'en-US'"></view>
                            </view>
                        </view>
                    </view>
                </view>

                <view class="section desc-section">
                    <text class="section-title">{{ $t('languageDescription') }}</text>
                    <text class="description">{{ $t('languageDescriptionText') }}</text>
                </view>

                <view class="button-container">
                    <button class="confirm-btn" @click="confirmLanguageChange">{{ $t('confirm') }}</button>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
import i18n from '../../utils/i18n';

export default {
    data() {
        return {
            currentLanguage: 'zh-CN'
        };
    },

    mounted() {
        const savedLanguage = uni.getStorageSync('language');

        if (savedLanguage) {
            this.currentLanguage = savedLanguage;
        }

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

        selectLanguage(lang) {
            this.currentLanguage = lang;

            i18n.setLanguage(lang);

            uni.showToast({
                title: this.$t('languageChanged'),
                icon: 'success'
            });
        },

        confirmLanguageChange() {
            uni.reLaunch({
                url: '/pages/home/home'
            });
        },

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

.language-page {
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

/* 标题栏 */
.title-bar {
    box-sizing: border-box;
    width: 100%;
    height: 34px;
    margin-bottom: 16px;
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

/* 内容区 */
.content {
    box-sizing: border-box;
    width: 100%;
    height: calc(100% - 50px);
    display: flex;
    flex-direction: column;
    gap: 14px;
}

.section {
    box-sizing: border-box;
    width: 100%;
    padding: 14px;
    border: 1.5px solid #ffcc80;
    border-radius: 14px;
    background: linear-gradient(135deg, #ffffff, #f3ecff);
    box-shadow: 0 4px 14px rgba(0, 100, 200, 0.13);
}

.section-title {
    display: block;
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
    margin-bottom: 12px;
}

/* 语言列表 */
.language-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
}

.language-item {
    box-sizing: border-box;
    width: 100%;
    min-height: 66px;
    padding: 12px;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.86);
    border: 1px solid #d0e3ff;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
}

.language-item.active {
    border-color: #0066cc;
    box-shadow: 0 0 0 2px rgba(0, 102, 204, 0.12);
    background: #ffffff;
}

.language-item:active {
    transform: scale(0.985);
    box-shadow: 0 2px 8px rgba(0, 100, 200, 0.12);
}

.language-info {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    justify-content: center;
}

.language-name {
    display: block;
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
    margin-bottom: 3px;
}

.language-code {
    display: block;
    font-size: 12px;
    line-height: 1.35;
    color: #667085;
}

/* 单选按钮 */
.radio {
    width: 20px;
    height: 20px;
    border: 2px solid #b8d1ff;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-left: 12px;
}

.radio.checked {
    border-color: #0066cc;
}

.radio-inner {
    width: 10px;
    height: 10px;
    background-color: #0066cc;
    border-radius: 50%;
}

/* 描述 */
.desc-section {
    min-height: 120px;
}

.description {
    display: block;
    font-size: 14px;
    line-height: 1.65;
    color: #667085;
}

/* 按钮 */
.button-container {
    margin-top: auto;
    width: 100%;
}

.confirm-btn {
    box-sizing: border-box;
    width: 100%;
    height: 42px;
    padding: 0 12px;
    border-radius: 11px;
    background: #0066cc;
    color: #ffffff;
    font-size: 15px;
    font-weight: 600;
    line-height: 42px;
    text-align: center;
    box-shadow: 0 3px 10px rgba(0, 100, 200, 0.18);
    display: flex;
    align-items: center;
    justify-content: center;
}

.confirm-btn:active {
    transform: scale(0.985);
}

/* 手机端真实尺寸 */
@media screen and (max-width: 430px) {
    .page-wrapper {
        align-items: stretch;
        justify-content: stretch;
    }

    .language-page {
        width: 100vw;
        height: 100vh;
        max-width: none;
        max-height: none;
        box-shadow: none;
    }
}

/* 小屏进一步压缩 */
@media screen and (max-width: 360px) {
    .language-page {
        padding-left: 12px;
        padding-right: 12px;
    }

    .title {
        font-size: 18px;
    }

    .section {
        padding: 12px;
    }

    .language-item {
        min-height: 62px;
        padding: 10px;
    }

    .language-name {
        font-size: 14px;
    }

    .language-code {
        font-size: 11px;
    }

    .description {
        font-size: 20px;
    }

    .confirm-btn {
        height: 40px;
        font-size: 14px;
    }
}
</style>