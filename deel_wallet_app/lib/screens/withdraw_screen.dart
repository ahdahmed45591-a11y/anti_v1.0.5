import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../api.dart';
import '../data.dart';
import 'common.dart';

class WithdrawScreen extends StatefulWidget {
  const WithdrawScreen({super.key});
  @override
  State<WithdrawScreen> createState() => _WithdrawScreenState();
}

class _WithdrawScreenState extends State<WithdrawScreen> {
  static const _methods = ['Wave', 'Orange Money', 'MTN MoMo', 'Moov Money'];
  final _amount = TextEditingController();
  final _phone = TextEditingController();
  String _method = _methods.first;
  bool _submitting = false;

  @override
  void initState() {
    super.initState();
    if (app.whatsapp.isNotEmpty) _phone.text = app.whatsapp;
  }

  @override
  void dispose() {
    _amount.dispose();
    _phone.dispose();
    super.dispose();
  }

  double get _value => double.tryParse(_amount.text) ?? 0;
  bool get _validAmount => _value >= 100 && _value <= 500 && _value <= app.balance;
  bool get _canSubmit => !_submitting && _validAmount && _phone.text.trim().length >= 8;

  Future<void> _submit() async {
    setState(() => _submitting = true);
    try {
      await Repo.withdraw(_value, _method, _phone.text.trim());
      await app.refresh();
      if (!mounted) return;
      await infoDialog(
        context,
        'Demande envoyée',
        'Votre retrait de ${_value.toInt()} FCFA via $_method est en attente de validation par l\'administrateur.',
      );
      if (mounted) Navigator.pop(context);
    } on ApiException catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text(e.message)));
      }
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Retrait')),
        body: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Text('Solde disponible : ${money(app.balance)}',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodyMedium),
              const SizedBox(height: 16),
              TextField(
                controller: _amount,
                autofocus: true,
                textAlign: TextAlign.center,
                keyboardType: TextInputType.number,
                inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                style: const TextStyle(fontSize: 40, fontWeight: FontWeight.w700),
                decoration: const InputDecoration(
                    hintText: '0', suffixText: 'FCFA', border: InputBorder.none),
                onChanged: (_) => setState(() {}),
              ),
              Text('Min : 100 FCFA • Max : 500 FCFA • Frais : 0 FCFA',
                  textAlign: TextAlign.center,
                  style: Theme.of(context).textTheme.bodySmall),
              const SizedBox(height: 20),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                alignment: WrapAlignment.center,
                children: [
                  for (final m in _methods)
                    ChoiceChip(
                      label: Text(m),
                      selected: _method == m,
                      onSelected: (_) => setState(() => _method = m),
                    ),
                ],
              ),
              const SizedBox(height: 16),
              TextField(
                controller: _phone,
                keyboardType: TextInputType.phone,
                decoration: const InputDecoration(
                  labelText: 'Numéro Mobile Money',
                  hintText: 'Ex: 0700000000',
                  border: OutlineInputBorder(),
                ),
                onChanged: (_) => setState(() {}),
              ),
              const Spacer(),
              FilledButton(
                onPressed: _canSubmit ? _submit : null,
                child: _submitting
                    ? const SizedBox(
                        width: 20,
                        height: 20,
                        child: CircularProgressIndicator(strokeWidth: 2, color: Colors.white))
                    : const Text('Demander le retrait'),
              ),
            ],
          ),
        ),
      );
}
