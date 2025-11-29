"""
支付视图
"""
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.conf import settings
from .models import Payment, Refund
from .serializers import (
    PaymentSerializer,
    CreatePaymentSerializer,
    RefundSerializer
)
from apps.orders.models import Order


class PaymentViewSet(viewsets.ModelViewSet):
    """
    支付管理视图集
    """
    serializer_class = PaymentSerializer
    filterset_fields = ['order', 'payment_method', 'status']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin':
            return Payment.objects.all()
        else:
            return Payment.objects.filter(order__user=user)

    @action(detail=False, methods=['post'])
    def create_payment(self, request):
        """
        创建支付
        """
        serializer = CreatePaymentSerializer(data=request.data)
        if serializer.is_valid():
            order_id = serializer.validated_data['order_id']
            payment_method = serializer.validated_data['payment_method']

            # 验证订单
            try:
                order = Order.objects.get(id=order_id)
                if request.user.user_type != 'admin' and order.user != request.user:
                    return Response(
                        {'error': '无权限操作此订单'},
                        status=status.HTTP_403_FORBIDDEN
                    )

                if order.status != 'pending':
                    return Response(
                        {'error': '订单状态不正确'},
                        status=status.HTTP_400_BAD_REQUEST
                    )

            except Order.DoesNotExist:
                return Response(
                    {'error': '订单不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # 创建支付记录
            payment = Payment.objects.create(
                order=order,
                payment_method=payment_method,
                amount=order.total_price
            )

            # 调用支付接口
            if payment_method == 'wechat':
                payment_info = self._create_wechat_payment(payment)
            elif payment_method == 'alipay':
                payment_info = self._create_alipay_payment(payment)
            else:
                return Response(
                    {'error': '不支持的支付方式'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def _create_wechat_payment(self, payment):
        """
        创建微信支付
        """
        # TODO: 集成微信支付SDK
        # 这里是示例代码，需要根据实际情况修改

        from wechatpy.pay import WeChatPay

        wechat_pay = WeChatPay(
            appid=settings.WECHAT_PAY_APP_ID,
            api_key=settings.WECHAT_PAY_API_KEY,
            mch_id=settings.WECHAT_PAY_MCH_ID,
        )

        # 生成预支付订单
        # result = wechat_pay.order.create(
        #     trade_type='NATIVE',  # 扫码支付
        #     body=f'订单支付-{payment.order.order_no}',
        #     out_trade_no=payment.payment_no,
        #     total_fee=int(payment.amount * 100),  # 单位：分
        #     notify_url='https://yourdomain.com/api/payments/wechat/callback/',
        # )

        # payment.qr_code = result['code_url']
        # payment.save()

        # 临时返回，实际应返回二维码URL
        payment.qr_code = 'wechat_qr_code_url'
        payment.save()

        return {'qr_code': payment.qr_code}

    def _create_alipay_payment(self, payment):
        """
        创建支付宝支付
        """
        # TODO: 集成支付宝SDK
        # 这里是示例代码，需要根据实际情况修改

        from alipay import AliPay

        # alipay = AliPay(
        #     appid=settings.ALIPAY_APP_ID,
        #     app_notify_url='https://yourdomain.com/api/payments/alipay/callback/',
        #     app_private_key_path=settings.ALIPAY_APP_PRIVATE_KEY_PATH,
        #     alipay_public_key_path=settings.ALIPAY_ALIPAY_PUBLIC_KEY_PATH,
        #     sign_type='RSA2',
        #     debug=settings.DEBUG
        # )

        # order_string = alipay.api_alipay_trade_page_pay(
        #     out_trade_no=payment.payment_no,
        #     total_amount=str(payment.amount),
        #     subject=f'订单支付-{payment.order.order_no}',
        #     return_url='https://yourdomain.com/payment/return/',
        #     notify_url='https://yourdomain.com/api/payments/alipay/callback/'
        # )

        # payment.payment_url = f'https://openapi.alipay.com/gateway.do?{order_string}'
        # payment.save()

        # 临时返回，实际应返回支付URL
        payment.payment_url = 'alipay_payment_url'
        payment.save()

        return {'payment_url': payment.payment_url}

    @action(detail=False, methods=['post'])
    def wechat_callback(self, request):
        """
        微信支付回调
        """
        # TODO: 处理微信支付回调
        # 验证签名、更新支付状态等
        return Response({'code': 'SUCCESS', 'message': '成功'})

    @action(detail=False, methods=['post'])
    def alipay_callback(self, request):
        """
        支付宝回调
        """
        # TODO: 处理支付宝回调
        # 验证签名、更新支付状态等
        return Response('success')

    @action(detail=True, methods=['get'])
    def query_status(self, request, pk=None):
        """
        查询支付状态
        """
        payment = self.get_object()
        # TODO: 调用第三方接口查询实际支付状态
        return Response(PaymentSerializer(payment).data)


class RefundViewSet(viewsets.ModelViewSet):
    """
    退款管理视图集
    """
    serializer_class = RefundSerializer
    filterset_fields = ['payment', 'status']

    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'admin':
            return Refund.objects.all()
        else:
            return Refund.objects.filter(payment__order__user=user)

    def perform_create(self, serializer):
        serializer.save(operator=self.request.user)

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        """
        处理退款（仅管理员）
        """
        if request.user.user_type != 'admin':
            return Response(
                {'error': '无权限'},
                status=status.HTTP_403_FORBIDDEN
            )

        refund = self.get_object()

        # TODO: 调用第三方退款接口
        # 这里是示例代码
        refund.status = 'success'
        refund.refunded_at = timezone.now()
        refund.save()

        # 更新支付状态
        refund.payment.status = 'refunded'
        refund.payment.save()

        return Response(RefundSerializer(refund).data)
