<template>
    <view class="page-wrapper">
        <view class="batch-page">
            <view class="title-bar">
                <button class="back-btn" @tap="goBack">‹</button>
                <text class="title">{{ $t('batchAnalysis') }}</text>
                <view class="title-placeholder"></view>
            </view>

            <view class="content">
                <view class="section upload-section">
                    <view class="section-header">
                        <text class="section-title">{{ $t('imageSelection') }}</text>
                        <text class="section-count">{{ imageFiles.length }} {{ $t('selectedCount') }}</text>
                    </view>

                    <view class="button-group">
                        <button class="btn primary-btn" @click="chooseImages">
                            {{ $t('uploadMultipleImages') }}
                        </button>

                        <button class="btn danger-btn" @click="clearImages">
                            {{ $t('clearSelection') }}
                        </button>
                    </view>

                    <view v-if="imageFiles.length === 0" class="empty-panel">
                        <text class="empty-icon">🧪</text>
                        <text class="empty-text">{{ $t('batchPlaceholder') }}</text>
                    </view>

                    <scroll-view v-else class="file-list" scroll-y="true">
                        <view class="file-item" v-for="(file, index) in imageFiles" :key="'file_' + index">
                            <view class="file-index">{{ index + 1 }}</view>

                            <image class="file-thumb" :src="file.path" mode="aspectFill"></image>

                            <view class="file-info">
                                <text class="file-name">{{ file.name }}</text>
                                <text class="file-path">{{ $t('selected') }}</text>
                            </view>
                        </view>
                    </scroll-view>
                </view>

                <view class="action-section">
                    <button class="analysis-btn" @click="startBatchAnalysis">
                        {{ $t('startBatchAnalysis') }}
                    </button>
                </view>

                <view class="section result-section">
                    <view class="section-header">
                        <text class="section-title">{{ $t('analysisResults') }}</text>
                        <text class="section-count">{{ results.length }} {{ $t('resultCount') }}</text>
                    </view>

                    <view v-if="results.length === 0" class="empty-result">
                        <text class="empty-result-title">{{ $t('noResults') }}</text>
                        <text class="empty-result-desc">{{ $t('batchResultDesc') }}</text>
                    </view>

                    <scroll-view v-else class="result-list" scroll-y="true">
                        <view class="result-item" v-for="(result, index) in results" :key="'res_' + index">
                            <view class="result-left">
                                <text class="result-index">{{ index + 1 }}</text>

                                <view class="result-info">
                                    <text class="result-name">{{ result.file_name }}</text>
                                    <text class="result-sub">{{ $t('tcRatio') }}</text>
                                </view>
                            </view>

                            <text class="result-value">{{ formatRatio(result.TC_gray_ratio) }}</text>
                        </view>
                    </scroll-view>
                </view>
            </view>
        </view>
    </view>
</template>

<script>
const API_BASE_URL = 'http://127.0.0.1:5000';

export default {
    data() {
        return {
            currentLanguage: uni.getStorageSync('language') || 'zh-CN',
            imageFiles: [],
            results: [],
            failedCount: 0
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

        chooseImages() {
            uni.chooseImage({
                count: 9,
                sourceType: ['album'],
                sizeType: ['original'],
                success: res => {
                    const tempFiles = res.tempFiles || [];
                    let newFiles = [];

                    if (tempFiles.length > 0) {
                        newFiles = tempFiles.map((file, index) => {
                            return {
                                path: file.path,
                                name: file.name || `Image_${this.imageFiles.length + index + 1}`
                            };
                        });
                    } else {
                        newFiles = (res.tempFilePaths || []).map((path, index) => {
                            return {
                                path,
                                name: `Image_${this.imageFiles.length + index + 1}`
                            };
                        });
                    }

                    this.imageFiles = [...this.imageFiles, ...newFiles];
                    this.results = [];
                    this.failedCount = 0;
                },
                fail: err => {
                    console.error('select image failed:', err);
                    this.showPopup(this.$t('selectImageFailed'));
                }
            });
        },

        clearImages() {
            this.imageFiles = [];
            this.results = [];
            this.failedCount = 0;
        },

        startBatchAnalysis() {
            if (this.imageFiles.length === 0) {
                this.showPopup(this.$t('pleaseSelectImageFirst'));
                return;
            }

            uni.showLoading({
                title: this.$t('batchProcessing')
            });

            const tasks = this.imageFiles.map(file => this.uploadSingleImage(file));

            Promise.all(tasks)
                .then(resList => {
                    uni.hideLoading();

                    this.results = resList.filter(item => !item.error);
                    this.failedCount = resList.filter(item => item.error).length;

                    if (this.failedCount > 0) {
                        this.showPopup(
                            `${this.results.length} ${this.$t('batchSuccessPartial')}，${this.failedCount} ${this.$t('batchFailedPartial')}`
                        );
                    } else {
                        this.showPopup(this.$t('batchAllDone'));
                    }
                })
                .catch(error => {
                    uni.hideLoading();
                    console.error(this.$t('batchFailed') + ':', error);
                    this.showPopup(this.$t('batchFailed'));
                });
        },

        uploadSingleImage(file) {
            return new Promise(resolve => {
                uni.uploadFile({
                    url: `${API_BASE_URL}/analyze_image`,
                    filePath: file.path,
                    name: 'image',
                    timeout: 15000,
                    success: res => {
                        try {
                            if (res.statusCode === 200) {
                                const data = JSON.parse(res.data);

                                resolve({
                                    file_name: file.name,
                                    TC_gray_ratio: Number(data.TC_gray_ratio)
                                });
                            } else {
                                resolve({
                                    file_name: file.name,
                                    error: true,
                                    message: res.data || this.$t('analysisFailed')
                                });
                            }
                        } catch (e) {
                            resolve({
                                file_name: file.name,
                                error: true,
                                message: this.$t('responseParseFailed')
                            });
                        }
                    },
                    fail: error => {
                        console.error(this.$t('uploadFailed') + ':', error);

                        resolve({
                            file_name: file.name,
                            error: true,
                            message: error.errMsg || this.$t('uploadFailed')
                        });
                    }
                });
            });
        },

        formatRatio(value) {
            const numberValue = Number(value);

            if (!Number.isFinite(numberValue)) {
                return '--';
            }

            return numberValue.toFixed(3);
        },

        showPopup(msg) {
            uni.showModal({
                title: this.$t('prompt'),
                content: msg,
                showCancel: false,
                confirmText: this.$t('ok')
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

.batch-page {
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

.content {
    box-sizing: border-box;
    width: 100%;
    height: calc(100% - 44px);
    display: flex;
    flex-direction: column;
    gap: 10px;
    overflow: hidden;
}

.section {
    box-sizing: border-box;
    width: 100%;
    border: 1.5px solid #ffcc80;
    border-radius: 14px;
    background: linear-gradient(135deg, #ffffff, #f3ecff);
    box-shadow: 0 4px 14px rgba(0, 100, 200, 0.13);
    overflow: hidden;
}

.section-header {
    box-sizing: border-box;
    width: 100%;
    height: 40px;
    padding: 9px 12px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    border-bottom: 1px solid rgba(208, 227, 255, 0.8);
}

.section-title {
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

.section-count {
    font-size: 12px;
    line-height: 1.35;
    color: #667085;
}

.upload-section {
    height: 346px;
}

.button-group {
    box-sizing: border-box;
    width: 100%;
    padding: 10px 10px 0;
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 8px;
}

.btn,
.analysis-btn {
    box-sizing: border-box;
    width: 100%;
    height: 38px;
    padding: 0 8px;
    border-radius: 10px;
    font-size: 13px;
    font-weight: 600;
    line-height: 1.2;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    box-shadow: 0 2px 7px rgba(0, 100, 200, 0.12);
}

.primary-btn,
.analysis-btn {
    background: #0066cc;
    color: #ffffff;
    border: 1px solid #0066cc;
}

.danger-btn {
    background: #fff1f0;
    color: #d92d20;
    border: 1px solid #ffccc7;
}

.btn:active,
.analysis-btn:active {
    transform: scale(0.98);
}

.empty-panel {
    box-sizing: border-box;
    width: calc(100% - 20px);
    height: 240px;
    margin: 10px auto;
    border-radius: 12px;
    background: rgba(255, 255, 255, 0.72);
    border: 1px dashed #b8d1ff;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8px;
}

.empty-icon {
    font-size: 34px;
    line-height: 1;
}

.empty-text {
    font-size: 12px;
    line-height: 1.45;
    color: #667085;
    text-align: center;
}

.file-list {
    box-sizing: border-box;
    width: calc(100% - 20px);
    height: 240px;
    margin: 10px auto;
}

.file-item {
    box-sizing: border-box;
    width: 100%;
    min-height: 62px;
    padding: 8px;
    margin-bottom: 8px;
    border-radius: 11px;
    background: rgba(255, 255, 255, 0.82);
    border: 1px solid rgba(208, 227, 255, 0.95);
    display: grid;
    grid-template-columns: 28px 48px minmax(0, 1fr);
    column-gap: 8px;
    align-items: center;
}

.file-index {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #e8f4ff;
    color: #0066cc;
    font-size: 12px;
    line-height: 24px;
    text-align: center;
    font-weight: 600;
}

.file-thumb {
    width: 48px;
    height: 48px;
    border-radius: 8px;
    background: #ffffff;
    border: 1px solid #d0e3ff;
}

.file-info {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 3px;
}

.file-name {
    display: block;
    font-size: 13px;
    line-height: 1.35;
    color: #2f3a4a;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.file-path {
    display: block;
    font-size: 11px;
    line-height: 1.35;
    color: #667085;
}

.action-section {
    width: 100%;
}

.analysis-btn {
    height: 42px;
    font-size: 15px;
}

.result-section {
    flex: 1;
    min-height: 0;
}

.empty-result {
    box-sizing: border-box;
    height: calc(100% - 40px);
    padding: 16px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
}

.empty-result-title {
    font-size: 15px;
    line-height: 1.35;
    font-weight: 600;
    color: #2f3a4a;
}

.empty-result-desc {
    font-size: 12px;
    line-height: 1.45;
    color: #667085;
    text-align: center;
}

.result-list {
    box-sizing: border-box;
    width: calc(100% - 20px);
    height: calc(100% - 50px);
    margin: 10px auto;
}

.result-item {
    box-sizing: border-box;
    width: 100%;
    min-height: 58px;
    padding: 9px 10px;
    margin-bottom: 8px;
    border-radius: 11px;
    background: rgba(255, 255, 255, 0.84);
    border: 1px solid rgba(208, 227, 255, 0.95);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
}

.result-left {
    flex: 1;
    min-width: 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

.result-index {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    background: #e8f4ff;
    color: #0066cc;
    font-size: 12px;
    line-height: 24px;
    text-align: center;
    font-weight: 600;
    flex-shrink: 0;
}

.result-info {
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 3px;
}

.result-name {
    display: block;
    font-size: 13px;
    line-height: 1.35;
    color: #2f3a4a;
    font-weight: 600;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

.result-sub {
    display: block;
    font-size: 11px;
    line-height: 1.35;
    color: #667085;
}

.result-value {
    min-width: 76px;
    text-align: right;
    font-size: 18px;
    line-height: 1.2;
    color: #0066cc;
    font-weight: 700;
}

@media screen and (max-width: 430px) {
    .page-wrapper {
        align-items: stretch;
        justify-content: stretch;
    }

    .batch-page {
        width: 100vw;
        height: 100vh;
        max-width: none;
        max-height: none;
        box-shadow: none;
    }
}

@media screen and (max-width: 360px) {
    .batch-page {
        padding-left: 10px;
        padding-right: 10px;
    }

    .title {
        font-size: 18px;
    }

    .upload-section {
        height: 326px;
    }

    .file-list,
    .empty-panel {
        height: 220px;
    }

    .btn {
        font-size: 12px;
        height: 36px;
    }

    .analysis-btn {
        height: 40px;
        font-size: 14px;
    }

    .result-value {
        font-size: 16px;
        min-width: 68px;
    }
}
</style>